from sqlalchemy import Column, String, Integer, Boolean, DateTime, JSON, ForeignKey, Text, ARRAY, Float, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

Base = declarative_base()

class EvaluationPeriod(Base):
    __tablename__ = "evaluation_periods"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    period_name = Column(String(100), nullable=False, unique=True)
    academic_semester = Column(String(50), nullable=False)
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    rosters = relationship("OfficialRoster", back_populates="period", cascade="all, delete-orphan")
    responses = relationship("SurveyResponse", back_populates="period", cascade="all, delete-orphan")
    exceptions = relationship("ExceptionLog", back_populates="period", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="period")
    metrics = relationship("ProcessedMetrics", back_populates="period", cascade="all, delete-orphan")
    variables = relationship("VariableDictionary", back_populates="period", cascade="all, delete-orphan")


class OfficialRoster(Base):
    __tablename__ = "official_roster"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    period_id = Column(UUID(as_uuid=True), ForeignKey("evaluation_periods.id", ondelete="CASCADE"), nullable=False)
    student_email = Column(String(255), nullable=False)
    student_id_number = Column(String(20))
    full_name = Column(String(255))
    faculty = Column(String(100))
    scholarship_type = Column(String(100))
    is_valid = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint('period_id', 'student_email', name='uq_period_email'),
    )
    
    # Relationships
    period = relationship("EvaluationPeriod", back_populates="rosters")


class VariableDictionary(Base):
    __tablename__ = "variable_dictionary"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    period_id = Column(UUID(as_uuid=True), ForeignKey("evaluation_periods.id", ondelete="CASCADE"), nullable=False)
    external_question_text = Column(String(500), nullable=False)
    internal_metric_name = Column(String(100), nullable=False)
    variable_type = Column(String(50))  # "likert", "text", "multiple_choice", etc.
    is_mapped = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    period = relationship("EvaluationPeriod", back_populates="variables")


class SurveyResponse(Base):
    __tablename__ = "survey_responses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    period_id = Column(UUID(as_uuid=True), ForeignKey("evaluation_periods.id", ondelete="CASCADE"), nullable=False)
    survey_unique_id = Column(String(255))
    respondent_email = Column(String(255))
    respondent_id_number = Column(String(20))
    response_data = Column(JSON)
    submission_timestamp = Column(DateTime)
    is_validated = Column(Boolean, default=False)
    is_duplicate = Column(Boolean, default=False)
    processed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint('period_id', 'survey_unique_id', 'respondent_email', name='uq_survey_response'),
    )
    
    # Relationships
    period = relationship("EvaluationPeriod", back_populates="responses")
    qualitative = relationship("QualitativeProcessing", back_populates="response", cascade="all, delete-orphan")


class ExceptionLog(Base):
    __tablename__ = "exceptions_log"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    period_id = Column(UUID(as_uuid=True), ForeignKey("evaluation_periods.id", ondelete="CASCADE"), nullable=False)
    exception_type = Column(String(50))  # "invalid_email", "duplicate", "not_in_roster", etc.
    survey_response_id = Column(UUID(as_uuid=True), ForeignKey("survey_responses.id"))
    description = Column(Text)
    is_resolved = Column(Boolean, default=False)
    resolution_notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    period = relationship("EvaluationPeriod", back_populates="exceptions")


class QualitativeProcessing(Base):
    __tablename__ = "qualitative_processing"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    survey_response_id = Column(UUID(as_uuid=True), ForeignKey("survey_responses.id", ondelete="CASCADE"), nullable=False)
    open_question_field = Column(String(255))
    extracted_keywords = Column(ARRAY(String))
    sentiment_theme = Column(String(100))
    theme_category = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    response = relationship("SurveyResponse", back_populates="qualitative")


class AuditLog(Base):
    __tablename__ = "audit_log"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    period_id = Column(UUID(as_uuid=True), ForeignKey("evaluation_periods.id", ondelete="SET NULL"))
    action_type = Column(String(100))  # "upload_roster", "sync_responses", "validate", etc.
    admin_user = Column(String(255))
    details = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)
    records_affected = Column(Integer, default=0)
    
    # Relationships
    period = relationship("EvaluationPeriod", back_populates="audit_logs")


class ProcessedMetrics(Base):
    __tablename__ = "processed_metrics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    period_id = Column(UUID(as_uuid=True), ForeignKey("evaluation_periods.id", ondelete="CASCADE"), nullable=False)
    metric_name = Column(String(100))
    metric_value = Column(Float)
    metric_type = Column(String(50))  # "average", "median", "percentage", etc.
    aggregation_type = Column(String(50))  # "overall", "by_faculty", "by_scholarship_type"
    faculty = Column(String(100))
    scholarship_type = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    period = relationship("EvaluationPeriod", back_populates="metrics")