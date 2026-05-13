import os
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://saib_user:saib_secure_password_2026@localhost:5432/saib_db"
    
    # API
    API_TITLE: str = "SAIB - Sistema de Análisis de Impacto de Becas"
    API_VERSION: str = "1.0.0-MVP"
    API_DESCRIPTION: str = "API para gestión y análisis de impacto de becas estudiantiles en Ecuador"
    
    # Security
    SECRET_KEY: str = "saib-secret-key-2026-ecuador-quito"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_FILE_TYPES: list = ["csv", "xlsx", "xls"]
    
    # NLP Configuration
    NLP_MIN_KEYWORD_LENGTH: int = 3
    NLP_MAX_KEYWORDS: int = 5
    
    # Anonymization
    ANONYMIZE_PII: bool = True
    PII_FIELDS: list = ["full_name", "student_email", "student_id_number"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()