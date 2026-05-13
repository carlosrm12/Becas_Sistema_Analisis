from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.schemas import (
    EvaluationPeriodCreate,
    EvaluationPeriodUpdate,
    EvaluationPeriodResponse
)
from app.models import EvaluationPeriod

router = APIRouter(
    prefix="/api/v1/periods",
    tags=["Evaluation Periods"],
    responses={404: {"description": "Período no encontrado"}}
)

@router.post("/", response_model=EvaluationPeriodResponse, status_code=status.HTTP_201_CREATED)
async def create_period(
    period_data: EvaluationPeriodCreate,
    db: Session = Depends(get_db)
):
    """
    Crear nuevo período de evaluación.
    Este es el paso inicial (Fase 1) del SAIB.
    """
    # Verificar que no existe período con el mismo nombre
    existing = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.period_name == period_data.period_name
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Período '{period_data.period_name}' ya existe"
        )
    
    new_period = EvaluationPeriod(
        period_name=period_data.period_name,
        academic_semester=period_data.academic_semester,
        end_date=period_data.end_date
    )
    
    db.add(new_period)
    db.commit()
    db.refresh(new_period)
    
    return new_period

@router.get("/", response_model=List[EvaluationPeriodResponse])
async def list_periods(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Listar todos los períodos de evaluación"""
    periods = db.query(EvaluationPeriod).offset(skip).limit(limit).all()
    return periods

@router.get("/{period_id}", response_model=EvaluationPeriodResponse)
async def get_period(
    period_id: UUID,
    db: Session = Depends(get_db)
):
    """Obtener detalles de un período específico"""
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    return period

@router.put("/{period_id}", response_model=EvaluationPeriodResponse)
async def update_period(
    period_id: UUID,
    period_data: EvaluationPeriodUpdate,
    db: Session = Depends(get_db)
):
    """Actualizar período de evaluación"""
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    update_data = period_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(period, key, value)
    
    period.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(period)
    
    return period

@router.delete("/{period_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_period(
    period_id: UUID,
    db: Session = Depends(get_db)
):
    """Eliminar período (y todos sus datos asociados)"""
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    db.delete(period)
    db.commit()