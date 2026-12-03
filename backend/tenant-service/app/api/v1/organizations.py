"""
Endpoints para Organizaciones
"""
from datetime import timedelta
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
from app.core.security import (
    CurrentUser,
    get_current_user,
    require_platform_admin,
    verify_organization_access,
)
from app.core.permissions import (
    PermissionValidator,
    get_permission_validator,
    PERMISSIONS,
)
from app.core.cache import (
    get_cache_manager,
    cache_key,
    CacheInvalidator,
)

router = APIRouter(
    prefix="/organizations",
    tags=["organizations"],
)


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
def create_organization(
    data: OrganizationCreate,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(require_platform_admin),
):
    """
    Crear una nueva organización
    - Solo administradores de plataforma pueden crear
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Requiere rol de administrador de plataforma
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
        # Asignar usuario como admin de la organización
        user_org = UserOrganization(
            user_id=user.user_id,
            organization_id=org.id,
            role_id=role.id,
            status="ACTIVE"
        )
        db.add(user_org)
    
    db.commit()
    
    # Invalidar caché
    cache = get_cache_manager()
    invalidator = CacheInvalidator(cache)
    invalidator.invalidate_user_permissions(user.user_id, org.id)
    
    return org


@router.get("", response_model=list[OrganizationResponse])
def list_organizations(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
):
    """
    Listar todas las organizaciones a las que el usuario tiene acceso
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Solo devuelve orgs donde el usuario es miembro
        ✅ Cachea por 1 hora
        ✅ Paginado (máximo 20 por defecto)
    """
    # Intentar obtener del caché primero
    cache = get_cache_manager()
    cache_key_str = cache_key("user", user.user_id, "organizations")
    cached_result = cache.get(cache_key_str)
    
    if cached_result is not None:
        # Aplicar paginación al resultado en caché
        orgs_cached = cached_result
        return orgs_cached[skip:skip + limit]
    
    # Obtener organizaciones donde el usuario es miembro activo
    orgs = db.scalars(
        select(Organization)
        .join(UserOrganization)
        .where(
            UserOrganization.user_id == user.user_id,
            UserOrganization.status == "ACTIVE",
            Organization.is_active == True,
        )
    ).all()
    
    # Guardar en caché (sin paginación, se pagina al retornar)
    cache.set(cache_key_str, orgs, timedelta(hours=1))
    
    # Paginar resultado
    return orgs[skip:skip + limit]


@router.get("/{organization_id}", response_model=OrganizationResponse)
def get_organization(
    organization_id: UUID,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
):
    """
    Obtener una organización por ID
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ El usuario debe ser miembro de la organización
        ✅ Cachea por 1 hora
    """
    # Intentar obtener del caché
    cache = get_cache_manager()
    cache_key_str = cache_key("org", organization_id)
    cached_org = cache.get(cache_key_str)
    
    if cached_org is not None:
        # Verificar acceso del usuario al caché
        verify_organization_access(user, type('obj', (object,), {"id": organization_id}), db)
        return cached_org
    
    org = db.scalar(
        select(Organization).where(Organization.id == organization_id)
    )
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organización no encontrada"
        )
    
    # Verificar acceso
    verify_organization_access(user, org, db)
    
    # Guardar en caché
    cache.set(cache_key_str, org, timedelta(hours=1))
    
    return org


@router.patch("/{organization_id}", response_model=OrganizationResponse)
def update_organization(
    organization_id: UUID,
    data: OrganizationUpdate,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Actualizar una organización
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Requiere permiso "organization.update" en la organización
    """
    org = db.scalar(
        select(Organization).where(Organization.id == organization_id)
    )
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organización no encontrada"
        )
    
    # Verificar acceso y permisos
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["ORGANIZATION_UPDATE"],
        organization_id,
        "No tienes permiso para actualizar esta organización"
    )
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(org, field, value)
    
    db.commit()
    db.refresh(org)
    
    # Invalidar caché
    cache = get_cache_manager()
    invalidator = CacheInvalidator(cache)
    invalidator.invalidate_organization(organization_id)
    
    return org


@router.delete("/{organization_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_organization(
    organization_id: UUID,
    db: Session = Depends(get_db_session),
    user: CurrentUser = Depends(get_current_user),
    validator: PermissionValidator = Depends(get_permission_validator),
):
    """
    Eliminar una organización (desactivarla con soft delete)
    
    Seguridad:
        ✅ Requiere autenticación JWT
        ✅ Requiere permiso "organization.delete" en la organización
    """
    org = db.scalar(
        select(Organization).where(Organization.id == organization_id)
    )
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organización no encontrada"
        )
    
    # Verificar acceso y permisos
    verify_organization_access(user, org, db)
    validator.assert_permission(
        PERMISSIONS["ORGANIZATION_DELETE"],
        organization_id,
        "No tienes permiso para eliminar esta organización"
    )
    
    org.is_active = False
    db.commit()
    
    # Invalidar caché
    cache = get_cache_manager()
    invalidator = CacheInvalidator(cache)
    invalidator.invalidate_organization(organization_id)

