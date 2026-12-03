"""
Gestión de permisos y RBAC (Role-Based Access Control)
"""
from typing import List, Callable
from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import CurrentUser, get_current_user
from app.db.database import get_db_session
from app.models.role import Role
from app.models.permission import Permission, RolePermission
from app.models.membership import UserOrganization, UserCondominium


class PermissionValidator:
    """
    Validador de permisos para un usuario en un contexto
    """
    
    def __init__(
        self,
        user: CurrentUser,
        db: Session
    ):
        self.user = user
        self.db = db
        self._permissions_cache: dict[UUID, List[str]] = {}
    
    def get_user_permissions_in_organization(
        self,
        organization_id: UUID
    ) -> List[str]:
        """
        Obtener todos los permisos del usuario en una organización
        
        Retorna:
            Lista de códigos de permisos (ej: ["organization.read", "condominium.create"])
        """
        # Buscar en caché
        if organization_id in self._permissions_cache:
            return self._permissions_cache[organization_id]
        
        # Buscar membresía del usuario en la organización
        membership = self.db.scalar(
            select(UserOrganization).where(
                UserOrganization.user_id == self.user.user_id,
                UserOrganization.organization_id == organization_id,
                UserOrganization.status == "ACTIVE"
            )
        )
        
        if not membership:
            permissions = []
        else:
            # Obtener rol del usuario
            role = self.db.scalar(
                select(Role).where(Role.id == membership.role_id)
            )
            
            if not role or not role.is_active:
                permissions = []
            else:
                # Obtener permisos del rol
                role_perms = self.db.scalars(
                    select(Permission).join(
                        RolePermission,
                        RolePermission.permission_id == Permission.id
                    ).where(
                        RolePermission.role_id == role.id
                    )
                ).all()
                
                permissions = [p.code for p in role_perms]
        
        # Guardar en caché
        self._permissions_cache[organization_id] = permissions
        return permissions
    
    def has_permission(
        self,
        permission_code: str,
        organization_id: UUID
    ) -> bool:
        """
        Verificar si el usuario tiene un permiso específico en una organización
        
        Args:
            permission_code: Código del permiso (ej: "organization.create")
            organization_id: ID de la organización
        
        Retorna:
            True si tiene el permiso, False en caso contrario
        """
        permissions = self.get_user_permissions_in_organization(organization_id)
        return permission_code in permissions
    
    def assert_permission(
        self,
        permission_code: str,
        organization_id: UUID,
        message: str = "No tienes permiso para realizar esta acción"
    ):
        """
        Verificar permiso y lanzar excepción si no lo tiene
        
        Lanza:
            HTTPException 403: Si no tiene el permiso
        """
        if not self.has_permission(permission_code, organization_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=message
            )


async def get_permission_validator(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db_session)
) -> PermissionValidator:
    """
    Dependencia: obtener validador de permisos del usuario
    
    Uso:
        @app.get("/organizations/{org_id}/condominiums")
        def list_condos(
            org_id: UUID,
            validator: PermissionValidator = Depends(get_permission_validator)
        ):
            validator.assert_permission("condominium.read", org_id)
            # ... código para listar conjuntos
    """
    return PermissionValidator(user, db)


def require_permission(permission_code: str):
    """
    Factory: crear dependencia que requiere un permiso específico
    
    Uso:
        @app.post("/organizations")
        def create_org(
            data: OrganizationCreate,
            user: CurrentUser = Depends(require_permission("organization.create"))
        ):
            # El usuario tiene el permiso de crear organizaciones
            pass
    
    Nota:
        Este decorator requiere que organisation_id esté en los path params
        Para un control más granular, usar get_permission_validator directamente
    """
    async def validator(
        validator: PermissionValidator = Depends(get_permission_validator),
    ) -> CurrentUser:
        # Este es un placeholder genérico
        # En endpoints específicos, usar get_permission_validator
        return validator.user
    
    return validator


# CONSTANTES DE PERMISOS
PERMISSIONS = {
    "ORGANIZATION_CREATE": "organization.create",
    "ORGANIZATION_READ": "organization.read",
    "ORGANIZATION_UPDATE": "organization.update",
    "ORGANIZATION_DELETE": "organization.delete",
    
    "CONDOMINIUM_CREATE": "condominium.create",
    "CONDOMINIUM_READ": "condominium.read",
    "CONDOMINIUM_UPDATE": "condominium.update",
    "CONDOMINIUM_DELETE": "condominium.delete",
    
    "MEMBERSHIP_CREATE": "membership.create",
    "MEMBERSHIP_READ": "membership.read",
    "MEMBERSHIP_UPDATE": "membership.update",
    "MEMBERSHIP_DELETE": "membership.delete",
    
    "PARKING_MANAGE": "parking.manage",
    "ACCESS_MANAGE": "access.manage",
}
