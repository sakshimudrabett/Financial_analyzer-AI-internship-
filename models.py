"""
Database Models
SQLAlchemy models for storing financial documents and analysis results.
BONUS FEATURE: Database integration for persistence.
"""

from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, Float, Integer, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
import enum
import uuid

Base = declarative_base()


class AnalysisStatusEnum(str, enum.Enum):
    """Status of analysis job"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class FinancialDocument(Base):
    """Stores uploaded financial documents"""
    __tablename__ = "financial_documents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)  # in bytes
    upload_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    content_type = Column(String(100), nullable=False)
    
    # Document metadata
    company_name = Column(String(255))
    document_type = Column(String(100))  # 10-K, 10-Q, Annual Report, etc.
    fiscal_period = Column(String(50))  # Q1 2024, FY 2023, etc.
    
    # Document status
    is_valid = Column(String(10), default="unknown")  # "yes", "no", "unknown"
    validation_notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<FinancialDocument(id={self.id}, filename={self.filename})>"


class AnalysisResult(Base):
    """Stores analysis results for documents"""
    __tablename__ = "analysis_results"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = Column(String(36), nullable=False)  # Reference to FinancialDocument
    
    # Query and status
    user_query = Column(Text, nullable=False)
    status = Column(SQLEnum(AnalysisStatusEnum), default=AnalysisStatusEnum.PENDING)
    
    # Analysis results
    verification_result = Column(Text)  # Document verification output
    financial_analysis = Column(Text)   # Financial analysis output
    investment_recommendations = Column(Text)  # Investment analysis output
    risk_assessment = Column(Text)      # Risk assessment output
    
    # Processing metadata
    processing_start_time = Column(DateTime)
    processing_end_time = Column(DateTime)
    processing_duration = Column(Float)  # in seconds
    error_message = Column(Text)  # If status is FAILED
    
    # Quality metrics
    confidence_score = Column(Float)  # 0-1 confidence in results
    data_quality_notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<AnalysisResult(id={self.id}, document_id={self.document_id}, status={self.status})>"


class User(Base):
    """Stores user information (basic version)"""
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False)
    username = Column(String(100), unique=True, nullable=False)
    api_key = Column(String(500), unique=True)  # For API access
    
    # User preferences
    max_concurrent_analyses = Column(Integer, default=5)
    storage_quota_mb = Column(Integer, default=1000)  # Max storage in MB
    
    # Status
    is_active = Column(String(10), default="yes")
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime)

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"


class AnalysisQueue(Base):
    """Queue for managing concurrent analysis jobs (BONUS FEATURE)"""
    __tablename__ = "analysis_queue"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = Column(String(36), nullable=False)
    analysis_result_id = Column(String(36), nullable=False)
    
    # Queue position and priority
    position = Column(Integer, nullable=False)  # Position in queue
    priority = Column(Integer, default=5)  # 1-10, higher = more urgent
    
    # Status
    status = Column(SQLEnum(AnalysisStatusEnum), default=AnalysisStatusEnum.PENDING)
    worker_id = Column(String(100))  # Which worker is processing this
    
    # Retry logic
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)

    def __repr__(self):
        return f"<AnalysisQueue(id={self.id}, status={self.status}, position={self.position})>"
