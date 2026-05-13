-- SAIB Database Initialization Script
-- Crear extensiones necesarias
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Tabla de Periodos de Evaluación
CREATE TABLE evaluation_periods (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period_name VARCHAR(100) NOT NULL UNIQUE,
    academic_semester VARCHAR(50) NOT NULL,
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Padrón Oficial (estudiantes becados)
CREATE TABLE official_roster (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period_id UUID NOT NULL REFERENCES evaluation_periods(id) ON DELETE CASCADE,
    student_email VARCHAR(255) NOT NULL,
    student_id_number VARCHAR(20),
    full_name VARCHAR(255),
    faculty VARCHAR(100),
    scholarship_type VARCHAR(100),
    is_valid BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(period_id, student_email),
    FOREIGN KEY(period_id) REFERENCES evaluation_periods(id)
);

-- Tabla de Diccionario de Variables (mapeo de preguntas)
CREATE TABLE variable_dictionary (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period_id UUID NOT NULL REFERENCES evaluation_periods(id) ON DELETE CASCADE,
    external_question_text VARCHAR(500) NOT NULL,
    internal_metric_name VARCHAR(100) NOT NULL,
    variable_type VARCHAR(50),
    is_mapped BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(period_id) REFERENCES evaluation_periods(id)
);

-- Tabla de Respuestas de Encuestas (raw data)
CREATE TABLE survey_responses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period_id UUID NOT NULL REFERENCES evaluation_periods(id) ON DELETE CASCADE,
    survey_unique_id VARCHAR(255),
    respondent_email VARCHAR(255),
    respondent_id_number VARCHAR(20),
    response_data JSONB,
    submission_timestamp TIMESTAMP,
    is_validated BOOLEAN DEFAULT FALSE,
    is_duplicate BOOLEAN DEFAULT FALSE,
    processed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(period_id) REFERENCES evaluation_periods(id),
    UNIQUE(period_id, survey_unique_id, respondent_email)
);

-- Tabla de Excepciones y Anomalías
CREATE TABLE exceptions_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period_id UUID NOT NULL REFERENCES evaluation_periods(id) ON DELETE CASCADE,
    exception_type VARCHAR(50),
    survey_response_id UUID REFERENCES survey_responses(id),
    description TEXT,
    is_resolved BOOLEAN DEFAULT FALSE,
    resolution_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(period_id) REFERENCES evaluation_periods(id)
);

-- Tabla de Procesamiento Cualitativo (NLP Keywords)
CREATE TABLE qualitative_processing (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    survey_response_id UUID NOT NULL REFERENCES survey_responses(id) ON DELETE CASCADE,
    open_question_field VARCHAR(255),
    extracted_keywords TEXT[],
    sentiment_theme VARCHAR(100),
    theme_category VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(survey_response_id) REFERENCES survey_responses(id)
);

-- Tabla de Audit Log (trazabilidad)
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period_id UUID REFERENCES evaluation_periods(id) ON DELETE SET NULL,
    action_type VARCHAR(100),
    admin_user VARCHAR(255),
    details JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    records_affected INTEGER DEFAULT 0
);

-- Tabla de Métricas Procesadas (agregadas)
CREATE TABLE processed_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period_id UUID NOT NULL REFERENCES evaluation_periods(id) ON DELETE CASCADE,
    metric_name VARCHAR(100),
    metric_value FLOAT,
    metric_type VARCHAR(50),
    aggregation_type VARCHAR(50),
    faculty VARCHAR(100),
    scholarship_type VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(period_id) REFERENCES evaluation_periods(id)
);

-- Índices para optimización
CREATE INDEX idx_survey_responses_period ON survey_responses(period_id);
CREATE INDEX idx_survey_responses_email ON survey_responses(respondent_email);
CREATE INDEX idx_official_roster_period ON official_roster(period_id);
CREATE INDEX idx_variable_dictionary_period ON variable_dictionary(period_id);
CREATE INDEX idx_exceptions_period ON exceptions_log(period_id);
CREATE INDEX idx_audit_log_period ON audit_log(period_id);
CREATE INDEX idx_processed_metrics_period ON processed_metrics(period_id);

-- Permisos de usuario (rol restringido para aplicación)
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO saib_user;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO saib_user;