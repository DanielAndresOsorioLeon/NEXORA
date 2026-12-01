"""
Schemas para Roles y Permisos
"""
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional

from app.models.role import RoleScope


class PermissionResponse(BaseModel):
    """Schema de respuesta para permiso"""
    id: UUID
    code: str
    description: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class RoleCreate(BaseModel):
    """Schema para crear un rol"""
    code: str = Field(..., min_length=3, max_length=50)
    name: str = Field(..., min_length=3, max_length=255)
    description: Optional[str] = None
    scope: RoleScope = RoleScope.ORGANIZATION


class RoleUpdate(BaseModel):
    """Schema para actualizar un rol"""
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class RoleResponse(BaseModel):
    """Schema de respuesta para rol"""
    id: UUID
    code: str
    name: str
    description: Optional[str]
    scope: RoleScope
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class RoleWithPermissionsResponse(RoleResponse):
    """Schema de respuesta para rol con permisos"""
    permissions: list[PermissionResponse] = []
