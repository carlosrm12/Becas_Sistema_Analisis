from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.database import get_db
from app.schemas import (
    VariableDictionaryCreate,
    VariableDictionaryUpdate,
    VariableDictionaryResponse
)
from app.models import EvaluationPeriod, VariableDictionary

router = APIRouter(
    prefix="/api/v1/variables",
    tags=["Variable Dictionary"],
    responses={404: {"description": "Recurso no encontrado"}}
)

@router.post("/", response_model=VariableDictionaryResponse, status_code=status.HTTP_201_CREATED)
async def create_variable_mapping(
    var_data: VariableDictionaryCreate,
    db: Session = Depends(get_db)
):
    """
    Crear mapeo de variable (pregunta externa -> métrica interna).
    Fase 1 del SAIB: Diccionario de Variables Dinámico
    
    Esto permite que el sistema sea agnóstico a cambios en el instrumento externo.
    """
    
    # Verificar período existe
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == var_data.period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    # Crear mapeo
    variable = VariableDictionary(
        period_id=var_data.period_id,
        external_question_text=var_data.external_question_text,
        internal_metric_name=var_data.internal_metric_name,
        variable_type=var_data.variable_type,
        is_mapped=True
    )
    
    db.add(variable)
    db.commit()
    db.refresh(variable)
    
    return variable

@router.get("/{period_id}", response_model=List[VariableDictionaryResponse])
async def get_variables(
    period_id: UUID,
    db: Session = Depends(get_db)
):
    """Obtener diccionario de variables de un período"""
    
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    variables = db.query(VariableDictionary).filter(
        VariableDictionary.period_id == period_id
    ).all()
    
    return variables

@router.put("/{variable_id}", response_model=VariableDictionaryResponse)
async def update_variable_mapping(
    variable_id: UUID,
    var_data: VariableDictionaryUpdate,
    db: Session = Depends(get_db)
):
    """Actualizar mapeo de variable"""
    
    variable = db.query(VariableDictionary).filter(
        VariableDictionary.id == variable_id
    ).first()
    
    if not variable:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variable no encontrada"
        )
    
    update_data = var_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(variable, key, value)
    
    db.commit()
    db.refresh(variable)
    
    return variable

@router.delete("/{variable_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_variable_mapping(
    variable_id: UUID,
    db: Session = Depends(get_db)
):
    """Eliminar mapeo de variable"""
    
    variable = db.query(VariableDictionary).filter(
        VariableDictionary.id == variable_id
    ).first()
    
    if not variable:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variable no encontrada"
        )
    
    db.delete(variable)
    db.commit()

@router.get("/{period_id}/count")
async def get_variables_count(
    period_id: UUID,
    db: Session = Depends(get_db)
):
    """Obtener cantidad de variables mapeadas"""
    
    period = db.query(EvaluationPeriod).filter(
        EvaluationPeriod.id == period_id
    ).first()
    
    if not period:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Período no encontrado"
        )
    
    total = db.query(VariableDictionary).filter(
        VariableDictionary.period_id == period_id
    ).count()
    
    mapped = db.query(VariableDictionary).filter(
        VariableDictionary.period_id == period_id,
        VariableDictionary.is_mapped == True
    ).count()
    
    return {
        "period_id": period_id,
        "total_variables": total,
        "mapped_variables": mapped,
        "mapping_completion": f"{(mapped/total*100):.1f}%" if total > 0 else "0%"
    }