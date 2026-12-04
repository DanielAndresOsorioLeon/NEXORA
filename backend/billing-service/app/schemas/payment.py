"""
Schemas de validación - Payment (Pagos)
FASE 5.3 - Billing Service
"""

from pydantic import BaseModel, Field, validator
from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

class PaymentStatusEnum(str, Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    PARTIAL = "PARTIAL"
    OVERDUE = "OVERDUE"
    CANCELLED = "CANCELLED"

# Request Schemas
class CreatePaymentRequest(BaseModel):
    """Schema para crear pago"""
    organization_id: UUID
    condominium_id: UUID
    membership_id: UUID
    invoice_id: Optional[UUID] = None
    
    period_month: str = Field(..., regex=r'^\d{4}-\d{2}$')  # YYYY-MM
    
    base_amount: Decimal = Field(..., gt=0, decimal_places=2)
    additional_charges: Decimal = Field(0, ge=0, decimal_places=2)
    discounts: Decimal = Field(0, ge=0, decimal_places=2)
    total_amount: Decimal = Field(..., gt=0, decimal_places=2)
    
    currency: str = "COP"
    
    payment_date: date
    due_date: date
    
    @validator('due_date')
    def validate_dates(cls, v, values):
        if 'payment_date' in values and v < values['payment_date']:
            raise ValueError('Due date cannot be before payment date')
        return v
    
    @validator('total_amount')
    def validate_total(cls, v, values):
        if 'base_amount' in values and 'additional_charges' in values and 'discounts' in values:
            expected = values['base_amount'] + values['additional_charges'] - values['discounts']
            if abs(v - expected) > Decimal('0.01'):
                raise ValueError('Total amount calculation is incorrect')
        return v

class MarkPaymentPaidRequest(BaseModel):
    """Schema para marcar pago como pagado"""
    payment_method: str = Field(..., min_length=1, max_length=50)
    reference_number: Optional[str] = Field(None, max_length=100)
    paid_date: Optional[date] = None

class UpdatePaymentRequest(BaseModel):
    """Schema para actualizar pago"""
    base_amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    additional_charges: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    discounts: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    due_date: Optional[date] = None
    
    class Config:
        from_attributes = True

# Response Schemas
class PaymentResponse(BaseModel):
    """Schema de respuesta para un pago"""
    id: UUID
    organization_id: UUID
    condominium_id: UUID
    membership_id: UUID
    invoice_id: Optional[UUID]
    
    period_month: str
    
    base_amount: Decimal
    additional_charges: Decimal
    discounts: Decimal
    total_amount: Decimal
    currency: str
    
    payment_date: date
    due_date: date
    actual_payment_date: Optional[date]
    
    status: str
    payment_method: Optional[str]
    reference_number: Optional[str]
    
    late_fees: Decimal
    
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    version: int
    
    class Config:
        from_attributes = True

class PaymentListResponse(BaseModel):
    """Schema para lista de pagos"""
    id: UUID
    membership_id: UUID
    period_month: str
    total_amount: Decimal
    status: str
    due_date: date
    
    class Config:
        from_attributes = True

class PaymentSummaryResponse(BaseModel):
    """Schema para resumen de pagos"""
    total_payments: int
    total_collected: Decimal
    total_pending: Decimal
    pending_count: int
    overdue_count: int
    overdue_amount: Decimal
    by_status: dict
    by_month: dict

class PaginatedPaymentResponse(BaseModel):
    """Schema para respuesta paginada"""
    data: list[PaymentResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
