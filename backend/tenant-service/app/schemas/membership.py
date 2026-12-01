"""
Schemas para Membresías
"""
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional

from app.models.membership import MembershipStatus


class UserOrganizationCreate(BaseModel):
    """Schema para crear membresía en organización"""
    user_id: UUID
    organization_id: UUID
    role_id: UUID
    status: MembershipStatus = MembershipStatus.ACTIVE


class UserOrganizationUpdate(BaseModel):
    """Schema para actualizar membresía en organización"""
    role_id: Optional[UUID] = None
    status: Optional[MembershipStatus] = None


class UserOrganizationResponse(BaseModel):
    """Schema de respuesta para membresía en organización"""
    id: UUID
    user_id: UUID
    organization_id: UUID
    role_id: UUID
    status: MembershipStatus
    joined_at: datetime
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserCondominiumCreate(BaseModel):
    """Schema para crear membresía en conjunto"""
    user_id: UUID
    condominium_id: UUID
    role_id: UUID
    unit_number: Optional[str] = None
    parking_slots: Optional[str] = None
    status: MembershipStatus = MembershipStatus.ACTIVE


class UserCondominiumUpdate(BaseModel):
    """Schema para actualizar membresía en conjunto"""
    role_id: Optional[UUID] = None
    unit_number: Optional[str] = None
    parking_slots: Optional[str] = None
    status: Optional[MembershipStatus] = None


class UserCondominiumResponse(BaseModel):
    """Schema de respuesta para membresía en conjunto"""
    id: UUID
    user_id: UUID
    condominium_id: UUID
    role_id: UUID
    unit_number: Optional[str]
    parking_slots: Optional[str]
    status: MembershipStatus
    joined_at: datetime
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
