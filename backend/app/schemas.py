from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

# ==================== EVALUATION PERIOD ====================

class EvaluationPeriodCreate(BaseModel):
    period_name: str = Field(..., min_length=3, max_length=100)
    academic_semester: str = Field(..., min_length=5)
    end_date: Optional[datetime] = None

class EvaluationPeriodUpdate(BaseModel):
    period_name: Optional[str] = None
    academic_semester: Optional[str] = None
    is_active: Optional[bool] = None
    end_date: Optional[datetime] = None

class EvaluationPeriodResponse(BaseModel):
    id: UUID
    period_name: str
    academic_semester: str
    start_date: datetime
    end_date: Optional[datetime]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== OFFICIAL ROSTER ====================

class OfficialRosterItem(BaseModel):
    student_email: str = Field(..., min_length=5)
    student_id_number: Optional[str] = None
    full_name: Optional[str] = None
    faculty: Optional[str] = None
    scholarship_type: Optional[str] = None

class OfficialRosterCreate(BaseModel):
    period_id: UUID
    students: List[OfficialRosterItem]
    
    @validator('students')
    def validate_students(cls, v):
        if not v or len(v) == 0:
            raise ValueError("Debe haber al menos un estudiante")
        return v

class OfficialRosterResponse(BaseModel):
    id: UUID
    period_id: UUID
    student_email: str
    student_id_number: Optional[str]
    full_name: Optional[str]
    faculty: Optional[str]
    scholarship_type: Optional[str]
    is_valid: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== VARIABLE DICTIONARY ====================

class VariableDictionaryCreate(BaseModel):
    period_id: UUID
    external_question_text: str = Field(..., min_length=5, max_length=500)
    internal_metric_name: str = Field(..., min_length=3, max_length=100)
    variable_type: str = Field(..., pattern="^(likert|text|multiple_choice|numeric|boolean)$")

class VariableDictionaryUpdate(BaseModel):
    external_question_text: Optional[str] = None
    internal_metric_name: Optional[str] = None
    variable_type: Optional[str] = None
    is_mapped: Optional[bool] = None

class VariableDictionaryResponse(BaseModel):
    id: UUID
    period_id: UUID
    external_question_text: str
    internal_metric_name: str
    variable_type: str
    is_mapped: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== SURVEY RESPONSE ====================

class SurveyResponseCreate(BaseModel):
    period_id: UUID
    survey_unique_id: str
    respondent_email: str
    respondent_id_number: Optional[str] = None
    response_data: Dict[str, Any]
    submission_timestamp: datetime

class SurveyResponseValidation(BaseModel):
    id: UUID
    is_valid: bool
    resolution_notes: Optional[str] = None

class SurveyResponseResponse(BaseModel):
    id: UUID
    period_id: UUID
    survey_unique_id: str
    respondent_email: str
    respondent_id_number: Optional[str]
    is_validated: bool
    is_duplicate: bool
    processed_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== EXCEPTIONS ====================

class ExceptionLogCreate(BaseModel):
    period_id: UUID
    exception_type: str
    survey_response_id: Optional[UUID] = None
    description: str

class ExceptionLogUpdate(BaseModel):
    is_resolved: bool = False
    resolution_notes: Optional[str] = None

class ExceptionLogResponse(BaseModel):
    id: UUID
    period_id: UUID
    exception_type: str
    description: str
    is_resolved: bool
    resolution_notes: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== SYNC & INGESTION ====================

class SyncIncrementalRequest(BaseModel):
    period_id: UUID
    file_name: str
    rows_count: int

class SyncIncrementalResponse(BaseModel):
    new_records: int
    duplicates_found: int
    validation_errors: int
    exceptions_logged: List[Dict[str, Any]]
    timestamp: datetime

# ==================== DASHBOARD & ANALYTICS ====================

class DashboardMetrics(BaseModel):
    total_responses: int
    validated_responses: int
    duplicates_detected: int
    validation_error_rate: float
    response_rate_percentage: float
    exceptions_pending: int
    last_sync: Optional[datetime]

class DetailedMetricsResponse(BaseModel):
    period_id: UUID
    metric_name: str
    metric_value: float
    metric_type: str
    faculty: Optional[str]
    scholarship_type: Optional[str]
    timestamp: datetime

# ==================== AUDIT LOG ====================

class AuditLogResponse(BaseModel):
    id: UUID
    period_id: Optional[UUID]
    action_type: str
    admin_user: str
    timestamp: datetime
    records_affected: int
    details: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True

# ==================== FILE UPLOAD ====================

class FileUploadResponse(BaseModel):
    filename: str
    size_bytes: int
    rows_processed: int
    upload_timestamp: datetime
    status: str  # "success", "partial", "error"
    message: str