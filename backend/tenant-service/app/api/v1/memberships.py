"""
Endpoints para Membresías
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid import UUID

from app.db.database import get_db_session
from app.models.membership import UserOrganization, UserCondominium, MembershipStatus
from app.models.role import Role
from app.models.organization import Organization
from app.models.condominium import Condominium
from app.schemas.membership import (
    UserOrganizationCreate,
    UserOrganizationUpdate,
    UserOrganizationResponse,
    UserCondominiumCreate,
    UserCondominiumUpdate,
    UserCondominiumResponse,
)

router = APIRouter(
    prefix="/memberships",
    tags=["memberships"],
)


# Endpoints para UserOrganization

@router.post("/organizations", response_model=UserOrganizationResponse, status_code=status.HTTP_201_CREATED)
def create_user_organization(
    data: UserOrganizationCreate,
    db: Session = Depends(get_db_session),
):
    """
    Crear membresía de usuario en organización
    """
    # Validar que la organización existe Y ESTÁ ACTIVA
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
    
    # Validar que el rol existe
    role = db.scalar(
        select(Role).where(Role.id == data.role_id)
    )
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rol no encontrado"
        )
    
    # Verificar que el usuario no esté ya vinculado
    existing = db.scalar(
        select(UserOrganization).where(
            UserOrganization.user_id == data.user_id,
            UserOrganization.organization_id == data.organization_id
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El usuario ya está vinculado a esta organización"
        )
    
    membership = UserOrganization(**data.model_dump())
    db.add(membership)
    db.commit()
    db.refresh(membership)
    return membership


@router.get("/organizations/{user_id}", response_model=list[UserOrganizationResponse])
def list_user_organizations(
    user_id: UUID,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db_session),
):
    """
    Listar membresías de un usuario en organizaciones
    """
    memberships = db.scalars(
        select(UserOrganization)
        .where(UserOrganization.user_id == user_id)
        .offset(skip)
        .limit(limit)
    ).all()
    return memberships


@router.patch("/organizations/{membership_id}", response_model=UserOrganizationResponse)
def update_user_organization(
    membership_id: UUID,
    data: UserOrganizationUpdate,
    db: Session = Depends(get_db_session),
):
    """
    Actualizar membresía en organización
    """
    membership = db.scalar(
        select(UserOrganization).where(UserOrganization.id == membership_id)
    )
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membresía no encontrada"
        )
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(membership, field, value)
    
    db.commit()
    db.refresh(membership)
    return membership


@router.delete("/organizations/{membership_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_organization(
    membership_id: UUID,
    db: Session = Depends(get_db_session),
):
    """
    Eliminar membresía en organización
    """
    membership = db.scalar(
        select(UserOrganization).where(UserOrganization.id == membership_id)
    )
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membresía no encontrada"
        )
    
    db.delete(membership)
    db.commit()


# Endpoints para UserCondominium

@router.post("/condominiums", response_model=UserCondominiumResponse, status_code=status.HTTP_201_CREATED)
def create_user_condominium(
    data: UserCondominiumCreate,
    db: Session = Depends(get_db_session),
):
    """
    Crear membresía de usuario en conjunto
    """
    # Validar que el conjunto existe Y ESTÁ ACTIVO
    condo = db.scalar(
        select(Condominium).where(
            Condominium.id == data.condominium_id,
            Condominium.is_active == True
        )
    )
    if not condo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conjunto no encontrado o inactivo"
        )
    
    # Validar que el rol existe
    role = db.scalar(
        select(Role).where(Role.id == data.role_id)
    )
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rol no encontrado"
        )
    
    # Verificar que el usuario no esté ya vinculado
    existing = db.scalar(
        select(UserCondominium).where(
            UserCondominium.user_id == data.user_id,
            UserCondominium.condominium_id == data.condominium_id
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El usuario ya está vinculado a este conjunto"
        )
    
    membership = UserCondominium(**data.model_dump())
    db.add(membership)
    db.commit()
    db.refresh(membership)
    return membership


@router.get("/condominiums/{user_id}", response_model=list[UserCondominiumResponse])
def list_user_condominiums(
    user_id: UUID,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db_session),
):
    """
    Listar membresías de un usuario en conjuntos
    """
    memberships = db.scalars(
        select(UserCondominium)
        .where(UserCondominium.user_id == user_id)
        .offset(skip)
        .limit(limit)
    ).all()
    return memberships


@router.patch("/condominiums/{membership_id}", response_model=UserCondominiumResponse)
def update_user_condominium(
    membership_id: UUID,
    data: UserCondominiumUpdate,
    db: Session = Depends(get_db_session),
):
    """
    Actualizar membresía en conjunto
    """
    membership = db.scalar(
        select(UserCondominium).where(UserCondominium.id == membership_id)
    )
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membresía no encontrada"
        )
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(membership, field, value)
    
    db.commit()
    db.refresh(membership)
    return membership


@router.delete("/condominiums/{membership_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_condominium(
    membership_id: UUID,
    db: Session = Depends(get_db_session),
):
    """
    Eliminar membresía en conjunto
    """
    membership = db.scalar(
        select(UserCondominium).where(UserCondominium.id == membership_id)
    )
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membresía no encontrada"
        )
    
    db.delete(membership)
    db.commit()
