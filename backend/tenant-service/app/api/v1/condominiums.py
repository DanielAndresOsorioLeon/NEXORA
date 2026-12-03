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
from app.core.security import (
    CurrentUser,
    get_current_user,
    verify_organization_access,
)
from app.core.permissions import (
    PermissionValidator,
    get_permission_validator,
    PERMISSIONS,
)

router = APIRouter(
    prefix="/condominiums",
    tags=["condominiums"],
)


@router.post("", response_model=CondominiumResponse, status_code=status.HTTP_201_CREATED)
def create_condominium(
    data: CondominiumCreate,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Crear un nuevo conjunto residencial
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Usuario debe ser miembro de la organización
        ✅ Requiere permiso "condominium.create"
        ✅ Organización debe estar activa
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
    
    # Verificar acceso y permisos
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["CONDOMINIUM_CREATE"],
        data.organization_id,
        "No tienes permiso para crear conjuntos en esta organización"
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
    limit: int = 20,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Listar conjuntos residenciales
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Si organization_id se proporciona, valida acceso del usuario
        ✅ Si no, solo lista orgs donde el usuario es miembro
        ✅ Paginado (máximo 20 por defecto)
    """
    if organization_id:
        # Verificar acceso a la organización específica
        org = db.scalar(select(Organization).where(Organization.id == organization_id))
        if not org:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Organización no encontrada"
            )
        verify_organization_access(user, org, db)
        validator.assert_permission(
            PERMISSIONS["CONDOMINIUM_READ"],
            organization_id,
            "No tienes permiso para ver conjuntos en esta organización"
        )
        
        query = select(Condominium).where(
            Condominium.organization_id == organization_id,
            Condominium.is_active == True
        )
    else:
        # Listar condominios de las organizaciones donde el usuario es miembro
        query = (
            select(Condominium)
            .join(Organization)
            .join(UserOrganization)
            .where(
                UserOrganization.user_id == user.user_id,
                UserOrganization.status == "ACTIVE",
                Organization.is_active == True,
                Condominium.is_active == True
            )
        )
    
    condos = db.scalars(
        query.offset(skip).limit(limit)
    ).all()
    return condos


@router.get("/{condominium_id}", response_model=CondominiumResponse)
def get_condominium(
    condominium_id: UUID,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Obtener un conjunto por ID
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Usuario debe ser miembro de la organización del conjunto
        ✅ Requiere permiso "condominium.read"
    """
    condo = db.scalar(
        select(Condominium).where(Condominium.id == condominium_id)
    )
    if not condo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conjunto no encontrado"
        )
    
    # Verificar acceso
    org = db.scalar(select(Organization).where(Organization.id == condo.organization_id))
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["CONDOMINIUM_READ"],
        condo.organization_id,
        "No tienes permiso para ver este conjunto"
    )
    
    return condo


@router.patch("/{condominium_id}", response_model=CondominiumResponse)
def update_condominium(
    condominium_id: UUID,
    data: CondominiumUpdate,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Actualizar un conjunto residencial
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Usuario debe ser miembro de la organización del conjunto
        ✅ Requiere permiso "condominium.update"
    """
    condo = db.scalar(
        select(Condominium).where(Condominium.id == condominium_id)
    )
    if not condo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conjunto no encontrado"
        )
    
    # Verificar acceso y permisos
    org = db.scalar(select(Organization).where(Organization.id == condo.organization_id))
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["CONDOMINIUM_UPDATE"],
        condo.organization_id,
        "No tienes permiso para actualizar este conjunto"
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
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Eliminar un conjunto (desactivarlo)
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Usuario debe ser miembro de la organización del conjunto
        ✅ Requiere permiso "condominium.delete"
        ✅ Soft delete: marca como inactivo en lugar de eliminar
    """
    condo = db.scalar(
        select(Condominium).where(Condominium.id == condominium_id)
    )
    if not condo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conjunto no encontrado"
        )
    
    # Verificar acceso y permisos
    org = db.scalar(select(Organization).where(Organization.id == condo.organization_id))
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["CONDOMINIUM_DELETE"],
        condo.organization_id,
        "No tienes permiso para eliminar este conjunto"
    )
    
    condo.is_active = False
    db.commit()
