"""
Schemas de validación - Invoice (Facturas)
FASE 5.3 - Billing Service
"""

from pydantic import BaseModel, Field, validator
from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID
from enum import Enum

class InvoiceStatusEnum(str, Enum):
    ISSUED = "ISSUED"
    SENT = "SENT"
    PAID = "PAID"
    OVERDUE = "OVERDUE"
    CANCELLED = "CANCELLED"

# Request Schemas
class CreateInvoiceRequest(BaseModel):
    """Schema para crear factura"""
    organization_id: UUID
    condominium_id: UUID
    membership_id: UUID
    
    invoice_number: str = Field(..., min_length=3, max_length=50)
    
    issue_date: date
    due_date: date
    
    concept: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    
    subtotal: Decimal = Field(..., gt=0, decimal_places=2)
    tax_amount: Decimal = Field(0, ge=0, decimal_places=2)
    discount_amount: Decimal = Field(0, ge=0, decimal_places=2)
    total_amount: Decimal = Field(..., gt=0, decimal_places=2)
    
    currency: str = "COP"
    
    notes: Optional[str] = None
    
    created_by: UUID
    
    @validator('due_date')
    def validate_dates(cls, v, values):
        if 'issue_date' in values and v < values['issue_date']:
            raise ValueError('Due date cannot be before issue date')
        return v
    
    @validator('total_amount')
    def validate_total(cls, v, values):
        if all(k in values for k in ['subtotal', 'tax_amount', 'discount_amount']):
            expected = values['subtotal'] + values['tax_amount'] - values['discount_amount']
            if abs(v - expected) > Decimal('0.01'):
                raise ValueError('Total amount calculation is incorrect')
        return v

class UpdateInvoiceRequest(BaseModel):
    """Schema para actualizar factura"""
    due_date: Optional[date] = None
    tax_amount: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    discount_amount: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    notes: Optional[str] = None
    
    class Config:
        from_attributes = True

class MarkInvoicePaidRequest(BaseModel):
    """Schema para marcar factura como pagada"""
    payment_reference: Optional[str] = Field(None, max_length=100)
    paid_date: Optional[date] = None

class SendInvoiceRequest(BaseModel):
    """Schema para enviar factura por email"""
    recipient_email: str = Field(..., min_length=5, max_length=255)
    custom_message: Optional[str] = None

# Response Schemas
class InvoiceResponse(BaseModel):
    """Schema de respuesta para una factura"""
    id: UUID
    organization_id: UUID
    condominium_id: UUID
    membership_id: UUID
    
    invoice_number: str
    
    issue_date: date
    due_date: date
    paid_date: Optional[date]
    
    concept: str
    description: Optional[str]
    
    subtotal: Decimal
    tax_amount: Decimal
    discount_amount: Decimal
    total_amount: Decimal
    currency: str
    
    status: str
    
    payment_reference: Optional[str]
    notes: Optional[str]
    
    document_url: Optional[str]
    
    created_by: UUID
    
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    version: int
    
    class Config:
        from_attributes = True

class InvoiceListResponse(BaseModel):
    """Schema para lista de facturas"""
    id: UUID
    invoice_number: str
    membership_id: UUID
    total_amount: Decimal
    status: str
    due_date: date
    created_at: datetime
    
    class Config:
        from_attributes = True

class InvoiceSummaryResponse(BaseModel):
    """Schema para resumen de facturas"""
    total_invoices: int
    total_amount: Decimal
    paid_amount: Decimal
    pending_amount: Decimal
    overdue_amount: Decimal
    by_status: dict
    average_payment_time: Optional[int]  # días

class PaginatedInvoiceResponse(BaseModel):
    """Schema para respuesta paginada"""
    data: list[InvoiceResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
