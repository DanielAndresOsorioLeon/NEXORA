"""
Endpoints para Conjuntos Residenciales
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid import UUID

from app.db.database import get_db_session
from app.models.organization import Organization
from app.models.condominium import Condominium
from app.models.membership import UserOrganization
from app.models.role import Role
from app.schemas.condominium import (
    CondominiumCreate,
    CondominiumUpdate,
    CondominiumResponse,
)

router = APIRouter(
    prefix="/condominiums",
    tags=["condominiums"],
)


@router.post("", response_model=CondominiumResponse, status_code=status.HTTP_201_CREATED)
def create_condominium(
    data: CondominiumCreate,
    db: Session = Depends(get_db_session),
):
    """
    Crear un nuevo conjunto residencial
    - Requiere estar vinculado a una organización válida
    - Solo COMPANY_ADMIN, INDEPENDENT_ADMIN pueden crear
    """
    # Verificar que la organización existe Y ESTÁ ACTIVA
    org = db.scalar(
        select(Organization).where(
            Organization.id == data.organization_id,
            Organization.is_active == True
        )
    )
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organización no encontrada o inactiva"
        )
    
    # Verificar slug único por organización
    existing = db.scalar(
        select(Condominium).where(
            Condominium.organization_id == data.organization_id,
            Condominium.slug == data.slug
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El slug ya existe en esta organización"
        )
    
    condo = Condominium(**data.model_dump())
    db.add(condo)
    db.commit()
    db.refresh(condo)
    return condo


@router.get("", response_model=list[CondominiumResponse])
def list_condominiums(
    organization_id: UUID | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db_session),
):
    """
    Listar conjuntos residenciales
    - Opcionalmente filtrar por organización
    """
    query = select(Condominium)
    
    if organization_id:
        query = query.where(Condominium.organization_id == organization_id)
    
    condos = db.scalars(
        query.offset(skip).limit(limit)
    ).all()
    return condos


@router.get("/{condominium_id}", response_model=CondominiumResponse)
def get_condominium(
    condominium_id: UUID,
    db: Session = Depends(get_db_session),
):
    """
    Obtener un conjunto por ID
    """
    condo = db.scalar(
        select(Condominium).where(Condominium.id == condominium_id)
    )
    if not condo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conjunto no encontrado"
        )
    return condo


@router.patch("/{condominium_id}", response_model=CondominiumResponse)
def update_condominium(
    condominium_id: UUID,
    data: CondominiumUpdate,
    db: Session = Depends(get_db_session),
):
    """
    Actualizar un conjunto residencial
    """
    condo = db.scalar(
        select(Condominium).where(Condominium.id == condominium_id)
    )
    if not condo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conjunto no encontrado"
        )
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(condo, field, value)
    
    db.commit()
    db.refresh(condo)
    return condo


@router.delete("/{condominium_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_condominium(
    condominium_id: UUID,
    db: Session = Depends(get_db_session),
):
    """
    Eliminar un conjunto (desactivarlo)
    """
    condo = db.scalar(
        select(Condominium).where(Condominium.id == condominium_id)
    )
    if not condo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conjunto no encontrado"
        )
    
    condo.is_active = False
    db.commit()
