"""
Schemas para Organizaciones
"""
from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from datetime import datetime
from typing import Optional

from app.models.organization import OrganizationType


class OrganizationCreate(BaseModel):
    """Schema para crear una organización"""
    name: str = Field(..., min_length=3, max_length=255)
    slug: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    organization_type: OrganizationType = OrganizationType.COMPANY
    nit: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None


class OrganizationUpdate(BaseModel):
    """Schema para actualizar una organización"""
    name: Optional[str] = None
    description: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    is_active: Optional[bool] = None


class OrganizationResponse(BaseModel):
    """Schema de respuesta para organización"""
    id: UUID
    name: str
    slug: str
    description: Optional[str]
    organization_type: OrganizationType
    nit: Optional[str]
    contact_email: Optional[str]
    contact_phone: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
