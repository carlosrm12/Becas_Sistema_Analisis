import pandas as pd
import logging
import hashlib
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any
from sqlalchemy.orm import Session
from uuid import UUID
from app.models import (
    SurveyResponse, OfficialRoster, ExceptionLog, 
    ProcessedMetrics, EvaluationPeriod, VariableDictionary,
    QualitativeProcessing, AuditLog
)
from app.config import settings

logger = logging.getLogger(__name__)

class ETLProcessor:
    """Motor ETL para procesamiento de datos de encuestas"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ==================== FASE 1: VALIDACIÓN ESTRICTA DE IDENTIDAD ====================
    
    def validate_survey_response(
        self, 
        period_id: UUID,
        respondent_email: str,
        respondent_id: Optional[str],
        survey_unique_id: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Validar que respondente está en padrón oficial y no es duplicado
        Returns: (is_valid, error_message)
        """
        
        # 1. Verificar que está en padrón
        roster_entry = self.db.query(OfficialRoster).filter(
            OfficialRoster.period_id == period_id,
            OfficialRoster.student_email == respondent_email,
            OfficialRoster.is_valid == True
        ).first()
        
        if not roster_entry:
            return False, f"Email {respondent_email} no está en padrón oficial"
        
        # 2. Verificar duplicado
        existing = self.db.query(SurveyResponse).filter(
            SurveyResponse.period_id == period_id,
            SurveyResponse.survey_unique_id == survey_unique_id,
            SurveyResponse.respondent_email == respondent_email
        ).first()
        
        if existing:
            return False, "Encuesta duplicada detectada"
        
        return True, None
    
    # ==================== FASE 2: SINCRONIZACIÓN INCREMENTAL ====================
    
    def parse_csv_file(self, file_path: str) -> pd.DataFrame:
        """Parsear archivo CSV/Excel"""
        try:
            if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                return pd.read_excel(file_path)
            else:
                return pd.read_csv(file_path)
        except Exception as e:
            logger.error(f"Error parseando archivo: {str(e)}")
            raise
    
    def sync_incremental(
        self,
        period_id: UUID,
        df: pd.DataFrame,
        admin_user: str = "system"
    ) -> Dict[str, Any]:
        """
        Sincronización incremental: procesar solo registros nuevos
        Retorna estadísticas de sincronización
        """
        stats = {
            "total_rows": len(df),
            "new_records": 0,
            "duplicates_skipped": 0,
            "validation_errors": 0,
            "exceptions_logged": [],
            "processed_response_ids": []
        }
        
        for idx, row in df.iterrows():
            try:
                # Extraer identificadores
                survey_id = self._generate_survey_id(row)
                email = row.get('email') or row.get('Email') or row.get('respondent_email')
                id_number = row.get('id') or row.get('ID') or row.get('student_id')
                timestamp = row.get('timestamp') or row.get('Timestamp') or datetime.utcnow()
                
                # Validar
                is_valid, error_msg = self.validate_survey_response(
                    period_id, email, id_number, survey_id
                )
                
                if not is_valid:
                    # Registrar excepción
                    exc = ExceptionLog(
                        period_id=period_id,
                        exception_type="validation_failed",
                        description=f"Fila {idx}: {error_msg}"
                    )
                    self.db.add(exc)
                    stats["validation_errors"] += 1
                    stats["exceptions_logged"].append(error_msg)
                    continue
                
                # Crear respuesta
                response_data = row.to_dict()
                response = SurveyResponse(
                    period_id=period_id,
                    survey_unique_id=survey_id,
                    respondent_email=email,
                    respondent_id_number=id_number,
                    response_data=response_data,
                    submission_timestamp=timestamp,
                    is_validated=True,
                    processed_at=datetime.utcnow()
                )
                
                self.db.add(response)
                stats["new_records"] += 1
                stats["processed_response_ids"].append(str(response.id))
                
            except Exception as e:
                logger.error(f"Error en fila {idx}: {str(e)}")
                stats["validation_errors"] += 1
        
        # Registrar en audit log
        self._audit_log(
            period_id, 
            "sync_incremental",
            admin_user,
            {
                "new_records": stats["new_records"],
                "errors": stats["validation_errors"]
            }
        )
        
        self.db.commit()
        return stats
    
    # ==================== PROCESAMIENTO CUALITATIVO ====================
    
    def extract_keywords_from_text(self, text: str) -> List[str]:
        """Extracción básica de keywords (sin NLTK para simplicidad)"""
        if not text:
            return []
        
        # Palabras clave comunes en becas ecuatorianas
        keywords_dict = {
            "transporte": ["transporte", "pasaje", "movilidad", "viaje"],
            "alimentación": ["comida", "alimento", "almuerzo", "desayuno", "comedor"],
            "vivienda": ["vivienda", "arriendo", "alquiler", "cuarto", "casa"],
            "materials": ["materiales", "libros", "útiles", "uniformes", "computadora"],
            "dinero": ["dinero", "recursos", "plata", "presupuesto", "fondos"],
            "trámites": ["trámites", "documentos", "burocracia", "procesos"],
            "impacto_positivo": ["mejoró", "excelente", "gracias", "feliz", "positivo"],
            "insuficiencia": ["insuficiente", "poco", "falta", "no alcanza"],
        }
        
        text_lower = text.lower()
        found_themes = []
        
        for theme, keywords in keywords_dict.items():
            for keyword in keywords:
                if keyword in text_lower:
                    found_themes.append(theme)
                    break
        
        return found_themes[:settings.NLP_MAX_KEYWORDS]
    
    # ==================== ANONIMIZACIÓN ====================
    
    def anonymize_pii(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Anonimizar datos personales identificables
        Requiere por LOPDP
        """
        if not settings.ANONYMIZE_PII:
            return data
        
        anonymized = data.copy()
        
        for field in settings.PII_FIELDS:
            if field in anonymized and anonymized[field]:
                # Hash del dato original
                hash_value = hashlib.sha256(
                    str(anonymized[field]).encode()
                ).hexdigest()[:8]
                anonymized[field] = f"ANON_{hash_value}"
        
        return anonymized
    
    # ==================== HELPERS ====================
    
    def _generate_survey_id(self, row: Dict) -> str:
        """Generar ID único para encuesta basado en timestamp y email"""
        email = row.get('email') or row.get('Email') or ''
        timestamp = str(row.get('timestamp') or datetime.utcnow())
        combined = f"{email}_{timestamp}"
        return hashlib.md5(combined.encode()).hexdigest()
    
    def _audit_log(
        self,
        period_id: UUID,
        action_type: str,
        admin_user: str,
        details: Dict
    ):
        """Registrar acción en audit log"""
        log = AuditLog(
            period_id=period_id,
            action_type=action_type,
            admin_user=admin_user,
            details=details,
            records_affected=details.get("new_records", 0)
        )
        self.db.add(log)
    
    # ==================== CÁLCULO DE MÉTRICAS ====================
    
    def calculate_metrics(self, period_id: UUID):
        """Calcular métricas agregadas para dashboard"""
        
        # Total de respuestas validadas
        total_validated = self.db.query(SurveyResponse).filter(
            SurveyResponse.period_id == period_id,
            SurveyResponse.is_validated == True
        ).count()
        
        # Tasa de respuesta
        total_roster = self.db.query(OfficialRoster).filter(
            OfficialRoster.period_id == period_id,
            OfficialRoster.is_valid == True
        ).count()
        
        response_rate = (total_validated / total_roster * 100) if total_roster > 0 else 0
        
        # Crear métrica de tasa de respuesta
        metric = ProcessedMetrics(
            period_id=period_id,
            metric_name="response_rate",
            metric_value=response_rate,
            metric_type="percentage",
            aggregation_type="overall"
        )
        self.db.add(metric)
        self.db.commit()
        
        return {
            "total_roster": total_roster,
            "total_validated": total_validated,
            "response_rate": response_rate
        }