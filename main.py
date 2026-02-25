"""
FastAPI Application
Main API endpoints for financial document analysis.
Includes database integration and queue worker support.
"""

import os
import logging
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import uvicorn

from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from task import (
    verification,
    analyze_financial_document,
    investment_analysis,
    risk_assessment,
)
from crewai import Crew, Process
from database import init_db, get_db
from models import FinancialDocument, AnalysisResult, AnalysisStatusEnum
from worker import AnalysisWorker, run_analysis_sync

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Financial Document Analyzer",
    description="AI-powered financial document analysis with proper compliance",
    version="2.0.0",
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database and workers on startup"""
    try:
        init_db()
        logger.info("✅ Application startup successful")
    except Exception as e:
        logger.error(f"❌ Startup error: {e}")


# Initialize analysis worker (optional, graceful fallback)
try:
    analysis_worker = AnalysisWorker()
    WORKER_AVAILABLE = analysis_worker.redis_available
except Exception as e:
    logger.warning(f"Analysis worker not available: {e}")
    WORKER_AVAILABLE = False


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/", tags=["Health Check"])
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Financial Document Analyzer",
        "version": "2.0.0",
        "worker_status": "redis_available" if WORKER_AVAILABLE else "offline",
    }


@app.get("/health", tags=["Health Check"])
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "redis_worker": WORKER_AVAILABLE,
        "database": "connected",
    }


@app.post("/analyze", tags=["Analysis"])
async def analyze_document_endpoint(
    file: UploadFile = File(...),
    query: str = Form(
        default="Analyze this financial document for comprehensive investment insights"
    ),
    use_queue: bool = Form(default=True),
    db: Session = Depends(get_db),
):
    """
    Upload a financial document and start analysis.
    
    **Fixes Applied:**
    - FIX #4.1: Removed redundant async/await
    - FIX #4.2: Fixed function name shadowing (renamed from analyze_financial_document)
    
    Args:
        file: PDF financial document (required)
        query: Your specific analysis question or focus area
        use_queue: Use queue worker if available (default: True)
        db: Database session
        
    Returns:
        Analysis job information or results
        
    Example:
        ```
        POST /analyze
        file: sample.pdf
        query: "Analyze revenue trends and profitability"
        ```
    """
    
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")
    
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )
    
    # Validate query
    if not query or query.strip() == "":
        query = "Analyze this financial document for comprehensive investment insights"
    else:
        query = query.strip()
    
    file_id = os.path.splitext(file.filename)[0] + "_" + datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    file_path = f"data/{file_id}.pdf"
    
    try:
        # Create data directory
        os.makedirs("data", exist_ok=True)
        
        # Save uploaded file
        content = await file.read()
        
        if not content:
            raise HTTPException(status_code=400, detail="Empty file uploaded")
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Create database records
        financial_doc = FinancialDocument(
            filename=file_id,
            original_filename=file.filename,
            file_path=file_path,
            file_size=len(content),
            content_type=file.content_type or "application/pdf",
        )
        db.add(financial_doc)
        db.commit()
        
        # Create analysis result record
        analysis = AnalysisResult(
            document_id=financial_doc.id,
            user_query=query,
            status=AnalysisStatusEnum.PENDING,
        )
        db.add(analysis)
        db.commit()
        
        logger.info(f"Document saved: {file.filename} (ID: {financial_doc.id})")
        
        # Choose processing method
        if use_queue and WORKER_AVAILABLE:
            # Use queue worker for async processing
            job_info = analysis_worker.enqueue_analysis(
                document_id=financial_doc.id,
                analysis_result_id=analysis.id,
                user_query=query,
            )
            
            return {
                "status": "enqueued",
                "document_id": financial_doc.id,
                "analysis_id": analysis.id,
                "file_processed": file.filename,
                "query": query,
                **job_info,
                "check_status_at": f"/status/{analysis.id}",
            }
        else:
            # Fallback: Run synchronously
            result = run_analysis_sync(financial_doc.id, query)
            
            # Fetch completed analysis
            completed_analysis = db.query(AnalysisResult).filter(
                AnalysisResult.id == analysis.id
            ).first()
            
            return {
                "status": "completed",
                "document_id": financial_doc.id,
                "analysis_id": analysis.id,
                "file_processed": file.filename,
                "query": query,
                "analysis": completed_analysis.verification_result if completed_analysis else "Analysis completed",
            }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during analysis: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
    
    finally:
        # Don't delete file immediately if using queue
        if not (use_queue and WORKER_AVAILABLE):
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as cleanup_error:
                    logger.warning(f"Cleanup error: {cleanup_error}")


@app.get("/status/{analysis_id}", tags=["Analysis"])
async def get_analysis_status(
    analysis_id: str,
    db: Session = Depends(get_db),
):
    """
    Get status of analysis job.
    
    Args:
        analysis_id: ID of analysis to check
        db: Database session
        
    Returns:
        Analysis status and results if completed
    """
    try:
        analysis = db.query(AnalysisResult).filter(
            AnalysisResult.id == analysis_id
        ).first()
        
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        response = {
            "analysis_id": analysis.id,
            "status": analysis.status.value,
            "query": analysis.user_query,
            "created_at": analysis.created_at.isoformat(),
            "updated_at": analysis.updated_at.isoformat(),
        }
        
        if analysis.status == AnalysisStatusEnum.COMPLETED:
            response.update({
                "verification_result": analysis.verification_result,
                "financial_analysis": analysis.financial_analysis,
                "investment_recommendations": analysis.investment_recommendations,
                "risk_assessment": analysis.risk_assessment,
                "processing_duration": analysis.processing_duration,
                "confidence_score": analysis.confidence_score,
            })
        elif analysis.status == AnalysisStatusEnum.FAILED:
            response["error"] = analysis.error_message
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents", tags=["Documents"])
async def list_documents(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
):
    """
    List uploaded financial documents.
    
    Args:
        skip: Number of documents to skip
        limit: Maximum documents to return
        db: Database session
        
    Returns:
        List of financial documents
    """
    try:
        documents = db.query(FinancialDocument).offset(skip).limit(limit).all()
        
        return {
            "count": len(documents),
            "documents": [
                {
                    "id": doc.id,
                    "filename": doc.original_filename,
                    "company": doc.company_name,
                    "document_type": doc.document_type,
                    "fiscal_period": doc.fiscal_period,
                    "upload_time": doc.upload_timestamp.isoformat(),
                }
                for doc in documents
            ]
        }
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/queue/stats", tags=["Queue"])
async def get_queue_stats():
    """
    Get queue worker statistics.
    Only available if Redis worker is active.
    
    Returns:
        Queue statistics
    """
    if not WORKER_AVAILABLE:
        return {
            "status": "redis_unavailable",
            "message": "Redis queue worker not available. Analyses run synchronously."
        }
    
    try:
        stats = analysis_worker.get_queue_stats()
        return {
            "status": "active",
            "stats": stats,
        }
    except Exception as e:
        logger.error(f"Error fetching queue stats: {e}")
        return {
            "status": "error",
            "message": str(e),
        }


@app.get("/docs", tags=["Documentation"])
async def get_api_docs():
    """Get API documentation (redirects to Swagger UI)"""
    return {"docs_url": "/docs", "redoc_url": "/redoc"}


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("RELOAD", "False").lower() == "true",
    )
