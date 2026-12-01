"""
Schemas de la aplicación
"""
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
)
from app.schemas.condominium import (
    CondominiumCreate,
    CondominiumUpdate,
    CondominiumResponse,
)
from app.schemas.membership import (
    UserOrganizationCreate,
    UserOrganizationUpdate,
    UserOrganizationResponse,
    UserCondominiumCreate,
    UserCondominiumUpdate,
    UserCondominiumResponse,
)
from app.schemas.role import (
    RoleCreate,
    RoleUpdate,
    RoleResponse,
    RoleWithPermissionsResponse,
    PermissionResponse,
)

__all__ = [
    "OrganizationCreate",
    "OrganizationUpdate",
    "OrganizationResponse",
    "CondominiumCreate",
    "CondominiumUpdate",
    "CondominiumResponse",
    "UserOrganizationCreate",
    "UserOrganizationUpdate",
    "UserOrganizationResponse",
    "UserCondominiumCreate",
    "UserCondominiumUpdate",
    "UserCondominiumResponse",
    "RoleCreate",
    "RoleUpdate",
    "RoleResponse",
    "RoleWithPermissionsResponse",
    "PermissionResponse",
]