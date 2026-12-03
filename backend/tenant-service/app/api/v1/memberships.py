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
    prefix="/memberships",
    tags=["memberships"],
)


# Endpoints para UserOrganization

@router.post("/organizations", response_model=UserOrganizationResponse, status_code=status.HTTP_201_CREATED)
def create_user_organization(
    data: UserOrganizationCreate,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Crear membresía de usuario en organización
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Usuario debe ser miembro de la organización
        ✅ Requiere permiso "membership.create"
        ✅ Validar que el rol y organización existen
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
    
    # Verificar acceso y permisos
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["MEMBERSHIP_CREATE"],
        data.organization_id,
        "No tienes permiso para crear membresías en esta organización"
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
    limit: int = 20,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
):
    """
    Listar membresías de un usuario en organizaciones
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Un usuario solo puede ver sus propias membresías, o todas si es PLATFORM_ADMIN
        ✅ Paginado (máximo 20 por defecto)
    """
    # Verificar que el usuario puede ver estos datos
    # Criterios:
    # 1. Es el mismo usuario (sus propias membresías)
    # 2. O es un admin de la organización
    
    if user.user_id != user_id:
        # No es el mismo usuario, revisar si es admin
        # Por ahora solo el usuario propietario puede ver sus membresías
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para ver las membresías de otro usuario"
        )
    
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
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Actualizar membresía en organización
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Usuario debe tener permiso en la organización
        ✅ Requiere permiso "membership.update"
    """
    membership = db.scalar(
        select(UserOrganization).where(UserOrganization.id == membership_id)
    )
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membresía no encontrada"
        )
    
    # Verificar acceso
    org = db.scalar(select(Organization).where(Organization.id == membership.organization_id))
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["MEMBERSHIP_UPDATE"],
        membership.organization_id,
        "No tienes permiso para actualizar membresías en esta organización"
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
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Eliminar membresía en organización
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Usuario debe tener permiso en la organización
        ✅ Requiere permiso "membership.delete"
    """
    membership = db.scalar(
        select(UserOrganization).where(UserOrganization.id == membership_id)
    )
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membresía no encontrada"
        )
    
    # Verificar acceso
    org = db.scalar(select(Organization).where(Organization.id == membership.organization_id))
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["MEMBERSHIP_DELETE"],
        membership.organization_id,
        "No tienes permiso para eliminar membresías en esta organización"
    )
    
    db.delete(membership)
    db.commit()


# Endpoints para UserCondominium

@router.post("/condominiums", response_model=UserCondominiumResponse, status_code=status.HTTP_201_CREATED)
def create_user_condominium(
    data: UserCondominiumCreate,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Crear membresía de usuario en conjunto
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Usuario debe ser miembro de la organización del conjunto
        ✅ Requiere permiso "membership.create"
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
    
    # Verificar acceso a la organización del conjunto
    org = db.scalar(select(Organization).where(Organization.id == condo.organization_id))
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["MEMBERSHIP_CREATE"],
        condo.organization_id,
        "No tienes permiso para crear membresías en esta organización"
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
    limit: int = 20,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
):
    """
    Listar membresías de un usuario en conjuntos
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Un usuario solo puede ver sus propias membresías
        ✅ Paginado (máximo 20 por defecto)
    """
    if user.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para ver las membresías de otro usuario"
        )
    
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
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Actualizar membresía en conjunto
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Usuario debe tener permiso en la organización del conjunto
        ✅ Requiere permiso "membership.update"
    """
    membership = db.scalar(
        select(UserCondominium).where(UserCondominium.id == membership_id)
    )
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membresía no encontrada"
        )
    
    # Verificar acceso
    condo = db.scalar(select(Condominium).where(Condominium.id == membership.condominium_id))
    org = db.scalar(select(Organization).where(Organization.id == condo.organization_id))
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["MEMBERSHIP_UPDATE"],
        condo.organization_id,
        "No tienes permiso para actualizar membresías en esta organización"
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
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Eliminar membresía en conjunto
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Usuario debe tener permiso en la organización del conjunto
        ✅ Requiere permiso "membership.delete"
    """
    membership = db.scalar(
        select(UserCondominium).where(UserCondominium.id == membership_id)
    )
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membresía no encontrada"
        )
    
    # Verificar acceso
    condo = db.scalar(select(Condominium).where(Condominium.id == membership.condominium_id))
    org = db.scalar(select(Organization).where(Organization.id == condo.organization_id))
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["MEMBERSHIP_DELETE"],
        condo.organization_id,
        "No tienes permiso para eliminar membresías en esta organización"
    )
    
    db.delete(membership)
    db.commit()
