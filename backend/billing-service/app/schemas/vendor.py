"""
Schemas de validación - Vendor (Proveedores)
FASE 5.3 - Billing Service
"""

from pydantic import BaseModel, Field, validator, EmailStr
from datetime import datetime
from typing import Optional
from uuid import UUID

# Request Schemas
class CreateVendorRequest(BaseModel):
    """Schema para crear proveedor"""
    organization_id: UUID
    
    name: str = Field(..., min_length=3, max_length=255)
    business_id: Optional[str] = Field(None, max_length=50)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    
    address: Optional[str] = Field(None, max_length=500)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    
    contact_person: Optional[str] = Field(None, max_length=255)
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = Field(None, max_length=20)
    
    payment_terms: Optional[str] = Field(None, max_length=100)
    
    bank_account_number: Optional[str] = Field(None, max_length=50)
    bank_name: Optional[str] = Field(None, max_length=255)
    
    notes: Optional[str] = None

class UpdateVendorRequest(BaseModel):
    """Schema para actualizar proveedor"""
    name: Optional[str] = Field(None, min_length=3, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    
    contact_person: Optional[str] = Field(None, max_length=255)
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = Field(None, max_length=20)
    
    payment_terms: Optional[str] = Field(None, max_length=100)
    
    bank_account_number: Optional[str] = Field(None, max_length=50)
    bank_name: Optional[str] = Field(None, max_length=255)
    
    notes: Optional[str] = None
    
    class Config:
        from_attributes = True

# Response Schemas
class VendorResponse(BaseModel):
    """Schema de respuesta para un proveedor"""
    id: UUID
    organization_id: UUID
    
    name: str
    business_id: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    
    address: Optional[str]
    city: Optional[str]
    state: Optional[str]
    postal_code: Optional[str]
    
    contact_person: Optional[str]
    contact_email: Optional[str]
    contact_phone: Optional[str]
    
    payment_terms: Optional[str]
    
    is_active: bool
    
    bank_account_number: Optional[str]
    bank_name: Optional[str]
    
    notes: Optional[str]
    
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    version: int
    
    class Config:
        from_attributes = True

class VendorListResponse(BaseModel):
    """Schema para lista de proveedores"""
    id: UUID
    name: str
    business_id: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class VendorSummaryResponse(BaseModel):
    """Schema para resumen de proveedores"""
    total_vendors: int
    active_vendors: int
    inactive_vendors: int
    total_expenses_paid: Optional[float]
    by_category: dict

class PaginatedVendorResponse(BaseModel):
    """Schema para respuesta paginada"""
    data: list[VendorResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
