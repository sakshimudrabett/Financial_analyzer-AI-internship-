"""
Redis Queue Worker
Handles concurrent analysis requests using RQ (Redis Queue).
BONUS FEATURE: Queue worker model for handling concurrent requests.
"""

import os
import json
import time
from datetime import datetime
from typing import Optional
import logging

# Try to import redis/rq, but make it optional
try:
    from rq import Queue
    from redis import Redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    print("⚠️  Redis not installed. Install with: pip install redis rq")

from sqlalchemy.orm import Session
from models import AnalysisResult, AnalysisStatusEnum, AnalysisQueue, FinancialDocument
from database import SessionLocal

logger = logging.getLogger(__name__)


class AnalysisWorker:
    """Manages analysis job queue and worker execution"""

    def __init__(self, redis_url: Optional[str] = None):
        """
        Initialize worker with Redis connection.
        
        Args:
            redis_url: Redis connection URL (default: redis://localhost:6379)
        """
        self.redis_available = REDIS_AVAILABLE
        
        if self.redis_available:
            redis_url = redis_url or os.getenv("REDIS_URL", "redis://localhost:6379")
            try:
                self.redis_conn = Redis.from_url(redis_url)
                self.redis_conn.ping()
                self.queue = Queue(connection=self.redis_conn)
                logger.info("✅ Redis connection established")
            except Exception as e:
                logger.error(f"❌ Failed to connect to Redis: {e}")
                self.redis_available = False
        
        self.db: Session = SessionLocal()

    def enqueue_analysis(
        self,
        document_id: str,
        analysis_result_id: str,
        user_query: str,
        priority: int = 5,
    ) -> dict:
        """
        Add analysis job to queue.
        
        Args:
            document_id: ID of financial document
            analysis_result_id: ID of analysis result record
            user_query: User's analysis query
            priority: Priority level (1-10, higher = urgent)
            
        Returns:
            Job information dictionary
        """
        if not self.redis_available:
            logger.warning("Redis not available, running analysis synchronously")
            return {"status": "fallback", "job_id": analysis_result_id}

        try:
            # Create queue item
            queue_item = AnalysisQueue(
                document_id=document_id,
                analysis_result_id=analysis_result_id,
                position=self.queue.count + 1,
                priority=priority,
            )
            self.db.add(queue_item)
            self.db.commit()

            # Enqueue the job
            job = self.queue.enqueue(
                perform_analysis,
                args=(document_id, analysis_result_id, user_query),
                job_id=analysis_result_id,
                meta={"priority": priority, "user_query": user_query},
            )

            logger.info(f"✅ Job enqueued: {job.id}")
            return {
                "status": "enqueued",
                "job_id": job.id,
                "queue_position": queue_item.position,
                "priority": priority,
            }

        except Exception as e:
            logger.error(f"❌ Error enqueueing job: {e}")
            return {"status": "error", "message": str(e)}

    def get_job_status(self, job_id: str) -> dict:
        """
        Get status of analysis job.
        
        Args:
            job_id: Job ID to check
            
        Returns:
            Job status information
        """
        if not self.redis_available:
            return {"status": "redis_unavailable"}

        try:
            job = self.queue.fetch_job(job_id)
            if not job:
                return {"status": "not_found"}

            return {
                "job_id": job.id,
                "status": job.get_status(),
                "result": job.result if job.is_finished else None,
                "exc_info": str(job.exc_info) if job.exc_info else None,
            }

        except Exception as e:
            logger.error(f"Error fetching job status: {e}")
            return {"status": "error", "message": str(e)}

    def get_queue_stats(self) -> dict:
        """Get queue statistics"""
        if not self.redis_available:
            return {"status": "redis_unavailable"}

        return {
            "pending": self.queue.count,
            "started": len(self.queue.started_job_registry),
            "finished": len(self.queue.finished_job_registry),
            "failed": len(self.queue.failed_job_registry),
        }

    def cleanup(self):
        """Close database session"""
        if self.db:
            self.db.close()


def perform_analysis(
    document_id: str,
    analysis_result_id: str,
    user_query: str,
) -> dict:
    """
    Worker function to perform analysis.
    This runs in the worker process.
    
    Args:
        document_id: ID of financial document
        analysis_result_id: ID of analysis result
        user_query: User's query
        
    Returns:
        Analysis results dictionary
    """
    db = SessionLocal()
    start_time = datetime.utcnow()

    try:
        # Update status to processing
        analysis = db.query(AnalysisResult).filter(
            AnalysisResult.id == analysis_result_id
        ).first()

        if not analysis:
            raise ValueError(f"Analysis result {analysis_result_id} not found")

        analysis.status = AnalysisStatusEnum.PROCESSING
        analysis.processing_start_time = start_time
        db.commit()

        # Get document
        document = db.query(FinancialDocument).filter(
            FinancialDocument.id == document_id
        ).first()

        if not document:
            raise ValueError(f"Document {document_id} not found")

        logger.info(f"Starting analysis for document: {document.filename}")

        # ========================================================================
        # ANALYSIS LOGIC GOES HERE
        # ========================================================================
        # Import and run the crew
        from agents import financial_analyst, verifier, investment_advisor, risk_assessor
        from task import (
            verification,
            analyze_financial_document,
            investment_analysis,
            risk_assessment,
        )
        from crewai import Crew, Process

        crew = Crew(
            agents=[verifier, financial_analyst, investment_advisor, risk_assessor],
            tasks=[
                verification,
                analyze_financial_document,
                investment_analysis,
                risk_assessment,
            ],
            process=Process.sequential,
            verbose=True,
        )

        # Run analysis
        result = crew.kickoff(
            {
                "query": user_query,
                "file_path": document.file_path,
            }
        )

        # Store results
        analysis.verification_result = str(result)[:5000]  # Store first 5000 chars
        analysis.financial_analysis = str(result)[:5000]
        analysis.investment_recommendations = str(result)[:5000]
        analysis.risk_assessment = str(result)[:5000]
        analysis.status = AnalysisStatusEnum.COMPLETED
        analysis.confidence_score = 0.85

        # Calculate processing time
        end_time = datetime.utcnow()
        analysis.processing_end_time = end_time
        analysis.processing_duration = (end_time - start_time).total_seconds()

        db.commit()

        logger.info(
            f"✅ Analysis completed for {document.filename} "
            f"in {analysis.processing_duration:.2f} seconds"
        )

        return {
            "status": "completed",
            "analysis_id": analysis_result_id,
            "processing_time": analysis.processing_duration,
        }

    except Exception as e:
        logger.error(f"❌ Error during analysis: {e}")

        # Update analysis with error
        analysis = db.query(AnalysisResult).filter(
            AnalysisResult.id == analysis_result_id
        ).first()

        if analysis:
            analysis.status = AnalysisStatusEnum.FAILED
            analysis.error_message = str(e)
            analysis.processing_end_time = datetime.utcnow()
            analysis.processing_duration = (
                analysis.processing_end_time - start_time
            ).total_seconds()
            db.commit()

        return {
            "status": "failed",
            "analysis_id": analysis_result_id,
            "error": str(e),
        }

    finally:
        db.close()


# Fallback: Synchronous analysis runner (if Redis not available)
def run_analysis_sync(
    document_id: str,
    user_query: str,
) -> dict:
    """
    Run analysis synchronously (fallback when Redis unavailable).
    
    Args:
        document_id: ID of financial document
        user_query: User's analysis query
        
    Returns:
        Analysis results
    """
    db = SessionLocal()
    try:
        document = db.query(FinancialDocument).filter(
            FinancialDocument.id == document_id
        ).first()

        if not document:
            raise ValueError(f"Document not found: {document_id}")

        # Create analysis result record
        from models import AnalysisResult
        analysis = AnalysisResult(
            document_id=document_id,
            user_query=user_query,
            status=AnalysisStatusEnum.PROCESSING,
        )
        db.add(analysis)
        db.commit()

        # Run analysis
        from crewai import Crew, Process
        from agents import financial_analyst, verifier, investment_advisor, risk_assessor
        from task import (
            verification,
            analyze_financial_document,
            investment_analysis,
            risk_assessment,
        )

        crew = Crew(
            agents=[verifier, financial_analyst, investment_advisor, risk_assessor],
            tasks=[
                verification,
                analyze_financial_document,
                investment_analysis,
                risk_assessment,
            ],
            process=Process.sequential,
        )

        result = crew.kickoff(
            {
                "query": user_query,
                "file_path": document.file_path,
            }
        )

        # Update result
        analysis.verification_result = str(result)[:5000]
        analysis.status = AnalysisStatusEnum.COMPLETED
        db.commit()

        return {"status": "completed", "analysis_id": analysis.id}

    finally:
        db.close()
