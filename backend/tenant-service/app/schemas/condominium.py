"""
Schemas para Conjuntos Residenciales
"""
from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from datetime import datetime
from typing import Optional

from app.models.condominium import CondominiumType


class CondominiumCreate(BaseModel):
    """Schema para crear un conjunto"""
    name: str = Field(..., min_length=3, max_length=255)
    slug: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    condominium_type: CondominiumType = CondominiumType.APARTMENT
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    admin_name: Optional[str] = None
    admin_email: Optional[EmailStr] = None
    admin_phone: Optional[str] = None
    total_units: Optional[float] = 0
    total_parkings: Optional[float] = 0


class CondominiumUpdate(BaseModel):
    """Schema para actualizar un conjunto"""
    name: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    admin_name: Optional[str] = None
    admin_email: Optional[EmailStr] = None
    admin_phone: Optional[str] = None
    total_units: Optional[float] = None
    total_parkings: Optional[float] = None
    is_active: Optional[bool] = None


class CondominiumResponse(BaseModel):
    """Schema de respuesta para conjunto"""
    id: UUID
    organization_id: UUID
    name: str
    slug: str
    description: Optional[str]
    condominium_type: CondominiumType
    address: Optional[str]
    city: Optional[str]
    state: Optional[str]
    zip_code: Optional[str]
    country: str
    admin_name: Optional[str]
    admin_email: Optional[str]
    admin_phone: Optional[str]
    total_units: float
    total_parkings: float
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
