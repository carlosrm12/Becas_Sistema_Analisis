from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
import pandas as pd
import io
import logging

from app.database import get_db
from app.schemas import (
    SyncIncrementalResponse,
    ExceptionLogResponse,
    SurveyResponseResponse,
    FileUploadResponse
)
from app.models import EvaluationPeriod, SurveyResponse, ExceptionLog
from app.etl_processor import ETLProcessor

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/sync",
    tags=["Survey Sync & Ingestion"],
    responses={404: {"description": "Recurso no encontrado"}}
)

@router.post("/{period_id}/upload-responses", response_model=SyncIncrementalResponse, status_code=status.HTTP_201_CREATED)
async def upload_survey_responses(
    period_id: UUID,
    file: UploadFile = File(...),
    admin_user: str = "system",
    db: Session = Depends(get_db)
):
    """
    Cargar respuestas de encuestas y ejecutar sincronización incremental.
    Fase 2 y 3 del SAIB.
    
    El sistema:
    1. Lee el archivo (CSV/Excel exportado de Google Forms o Microsoft Forms)
    2. Identifica registros nuevos basado en timestamp y email
    3. Valida cada respuesta contra el padrón oficial
    4. Aisla anomalías en bandeja de excepciones
    5. Procesa solo los registros validados
    """
    
    # Verificar período
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    try:
        # Leer archivo
        content = await file.read()
        
        if file.filename.endswith('.xlsx') or file.filename.endswith('.xls'):
            df = pd.read_excel(io.BytesIO(content))
        else:
            df = pd.read_csv(io.BytesIO(content))
        
        # Ejecutar sincronización incremental
        etl = ETLProcessor(db)
        stats = etl.sync_incremental(period_id, df, admin_user)
        
        return SyncIncrementalResponse(
            new_records=stats["new_records"],
            duplicates_found=stats["duplicates_skipped"],
            validation_errors=stats["validation_errors"],
            exceptions_logged=stats["exceptions_logged"],
            timestamp=pd.Timestamp.now().to_pydatetime()
        )
    
    except Exception as e:
        logger.error(f"Error en sincronización: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error procesando encuestas: {str(e)}"
        )

@router.get("/{period_id}/responses", response_model=List[SurveyResponseResponse])
async def get_survey_responses(
    period_id: UUID,
    validated_only: bool = False,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Obtener respuestas de encuestas de un período"""
    
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    query = db.query(SurveyResponse).filter(
        SurveyResponse.period_id == period_id
    )
    
    if validated_only:
        query = query.filter(SurveyResponse.is_validated == True)
    
    responses = query.offset(skip).limit(limit).all()
    
    return responses

@router.get("/{period_id}/exceptions", response_model=List[ExceptionLogResponse])
async def get_exceptions(
    period_id: UUID,
    resolved_only: bool = False,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Obtener bandeja de excepciones (anomalías detectadas).
    El administrador puede revisar y resolver aquí.
    """
    
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    query = db.query(ExceptionLog).filter(
        ExceptionLog.period_id == period_id
    )
    
    if not resolved_only:
        query = query.filter(ExceptionLog.is_resolved == False)
    
    exceptions = query.offset(skip).limit(limit).all()
    
    return exceptions

@router.put("/exceptions/{exception_id}/resolve")
async def resolve_exception(
    exception_id: UUID,
    is_resolved: bool = True,
    resolution_notes: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Marcar excepción como resuelta"""
    
    exception = db.query(ExceptionLog).filter(
        ExceptionLog.id == exception_id
    ).first()
    
    if not exception:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Excepción no encontrada"
        )
    
    exception.is_resolved = is_resolved
    exception.resolution_notes = resolution_notes
    
    db.commit()
    db.refresh(exception)
    
    return {"status": "resolved", "exception_id": exception_id}

@router.get("/{period_id}/stats")
async def get_sync_statistics(
    period_id: UUID,
    db: Session = Depends(get_db)
):
    """Obtener estadísticas de sincronización del período"""
    
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    total = db.query(SurveyResponse).filter(
        SurveyResponse.period_id == period_id
    ).count()
    
    validated = db.query(SurveyResponse).filter(
        SurveyResponse.period_id == period_id,
        SurveyResponse.is_validated == True
    ).count()
    
    duplicates = db.query(SurveyResponse).filter(
        SurveyResponse.period_id == period_id,
        SurveyResponse.is_duplicate == True
    ).count()
    
    exceptions = db.query(ExceptionLog).filter(
        ExceptionLog.period_id == period_id,
        ExceptionLog.is_resolved == False
    ).count()
    
    return {
        "period_id": period_id,
        "total_responses": total,
        "validated_responses": validated,
        "duplicates_detected": duplicates,
        "pending_exceptions": exceptions,
        "validation_rate": f"{(validated/total*100):.1f}%" if total > 0 else "0%"
    }