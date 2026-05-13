from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
import pandas as pd
import io
import logging

from app.database import get_db
from app.schemas import (
    OfficialRosterResponse,
    FileUploadResponse
)
from app.models import EvaluationPeriod, OfficialRoster
from app.etl_processor import ETLProcessor

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/roster",
    tags=["Official Roster"],
    responses={404: {"description": "Recurso no encontrado"}}
)

@router.post("/{period_id}/upload", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_roster(
    period_id: UUID,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Cargar padrón oficial de estudiantes becados.
    Fase 1 del SAIB: Configuración Institucional y Blindaje de Datos
    
    Archivo esperado: CSV o Excel con columnas:
    - student_email (requerido)
    - student_id_number (opcional)
    - full_name (opcional)
    - faculty (opcional)
    - scholarship_type (opcional)
    """
    
    # Verificar que período existe
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Período {period_id} no encontrado"
        )
    
    try:
        # Leer archivo
        content = await file.read()
        
        if file.filename.endswith('.xlsx') or file.filename.endswith('.xls'):
            df = pd.read_excel(io.BytesIO(content))
        else:
            df = pd.read_csv(io.BytesIO(content))
        
        # Validar columnas
        if 'student_email' not in df.columns:
            # Intentar con aliases comunes
            email_col = None
            for col in df.columns:
                if 'email' in col.lower():
                    email_col = col
                    break
            if not email_col:
                raise ValueError("No se encontró columna 'student_email' o similar")
            df.rename(columns={email_col: 'student_email'}, inplace=True)
        
        # Procesar estudiantes
        rows_processed = 0
        duplicates_skipped = 0
        
        for idx, row in df.iterrows():
            email = row.get('student_email')
            
            if not email or pd.isna(email):
                continue
            
            email = str(email).strip()
            
            # Verificar duplicado en este período
            existing = db.query(OfficialRoster).filter(
                OfficialRoster.period_id == period_id,
                OfficialRoster.student_email == email
            ).first()
            
            if existing:
                duplicates_skipped += 1
                continue
            
            # Crear entrada en padrón
            roster_entry = OfficialRoster(
                period_id=period_id,
                student_email=email,
                student_id_number=str(row.get('student_id_number')).strip() if pd.notna(row.get('student_id_number')) else None,
                full_name=str(row.get('full_name')).strip() if pd.notna(row.get('full_name')) else None,
                faculty=str(row.get('faculty')).strip() if pd.notna(row.get('faculty')) else None,
                scholarship_type=str(row.get('scholarship_type')).strip() if pd.notna(row.get('scholarship_type')) else None
            )
            
            db.add(roster_entry)
            rows_processed += 1
        
        db.commit()
        
        return FileUploadResponse(
            filename=file.filename,
            size_bytes=len(content),
            rows_processed=rows_processed,
            upload_timestamp=pd.Timestamp.now().to_pydatetime(),
            status="success" if rows_processed > 0 else "error",
            message=f"Padrón cargado: {rows_processed} estudiantes insertados, {duplicates_skipped} duplicados omitidos"
        )
    
    except Exception as e:
        logger.error(f"Error cargando padrón: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error procesando archivo: {str(e)}"
        )

@router.get("/{period_id}", response_model=List[OfficialRosterResponse])
async def get_roster(
    period_id: UUID,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Obtener padrón oficial de un período"""
    
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    roster = db.query(OfficialRoster).filter(
        OfficialRoster.period_id == period_id
    ).offset(skip).limit(limit).all()
    
    return roster

@router.get("/{period_id}/count")
async def get_roster_count(
    period_id: UUID,
    db: Session = Depends(get_db)
):
    """Obtener cantidad de estudiantes en padrón"""
    
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    count = db.query(OfficialRoster).filter(
        OfficialRoster.period_id == period_id,
        OfficialRoster.is_valid == True
    ).count()
    
    return {"period_id": period_id, "total_students": count}

@router.delete("/{period_id}")
async def clear_roster(
    period_id: UUID,
    db: Session = Depends(get_db)
):
    """Limpiar padrón (eliminar todos los estudiantes de un período)"""
    
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    count = db.query(OfficialRoster).filter(
        OfficialRoster.period_id == period_id
    ).delete()
    
    db.commit()
    
    return {"deleted": count, "message": f"Padrón limpiado: {count} registros eliminados"}