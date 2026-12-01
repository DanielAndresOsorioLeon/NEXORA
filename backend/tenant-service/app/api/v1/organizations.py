"""
Endpoints para Organizaciones
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid import UUID

from app.db.database import get_db_session
from app.models.organization import Organization
from app.models.membership import UserOrganization
from app.models.role import Role, RoleScope
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
)

router = APIRouter(
    prefix="/organizations",
    tags=["organizations"],
)


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
def create_organization(
    data: OrganizationCreate,
    db: Session = Depends(get_db_session),
):
    """
    Crear una nueva organización
    - Solo administradores de plataforma pueden crear
    """
    # Verificar que el slug sea único
    existing = db.scalar(
        select(Organization).where(Organization.slug == data.slug)
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El slug ya existe"
        )
    
    org = Organization(**data.model_dump())
    db.add(org)
    db.flush()
    
    # Crear rol por defecto según tipo
    if data.organization_type.value == "COMPANY":
        role_code = "COMPANY_ADMIN"
    else:
        role_code = "INDEPENDENT_ADMIN"
    
    role = db.scalar(
        select(Role).where(Role.code == role_code)
    )
    
    if role:
        # Aquí se asignaría al usuario actual
        pass
    
    db.commit()
    return org


@router.get("", response_model=list[OrganizationResponse])
def list_organizations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db_session),
):
    """
    Listar todas las organizaciones
    """
    orgs = db.scalars(
        select(Organization)
        .offset(skip)
        .limit(limit)
    ).all()
    return orgs


@router.get("/{organization_id}", response_model=OrganizationResponse)
def get_organization(
    organization_id: UUID,
    db: Session = Depends(get_db_session),
):
    """
    Obtener una organización por ID
    """
    org = db.scalar(
        select(Organization).where(Organization.id == organization_id)
    )
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organización no encontrada"
        )
    return org


@router.patch("/{organization_id}", response_model=OrganizationResponse)
def update_organization(
    organization_id: UUID,
    data: OrganizationUpdate,
    db: Session = Depends(get_db_session),
):
    """
    Actualizar una organización
    """
    org = db.scalar(
        select(Organization).where(Organization.id == organization_id)
    )
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organización no encontrada"
        )
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(org, field, value)
    
    db.commit()
    db.refresh(org)
    return org


@router.delete("/{organization_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_organization(
    organization_id: UUID,
    db: Session = Depends(get_db_session),
):
    """
    Eliminar una organización (desactivarla)
    """
    org = db.scalar(
        select(Organization).where(Organization.id == organization_id)
    )
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organización no encontrada"
        )
    
    org.is_active = False
    db.commit()
