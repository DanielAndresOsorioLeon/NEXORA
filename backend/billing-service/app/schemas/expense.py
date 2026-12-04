"""
Schemas de validación - Expense (Gastos)
FASE 5.3 - Billing Service
"""

from pydantic import BaseModel, Field, validator
from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID
from enum import Enum

class ExpenseStatusEnum(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    PAID = "PAID"
    REJECTED = "REJECTED"

class ExpenseCategoryEnum(str, Enum):
    UTILITIES = "UTILITIES"
    MAINTENANCE = "MAINTENANCE"
    SECURITY = "SECURITY"
    CLEANING = "CLEANING"
    REPAIRS = "REPAIRS"
    ADMINISTRATION = "ADMINISTRATION"
    OTHER = "OTHER"

# Request Schemas
class CreateExpenseRequest(BaseModel):
    """Schema para crear gasto"""
    organization_id: UUID
    condominium_id: UUID
    vendor_id: Optional[UUID] = None
    
    category: ExpenseCategoryEnum
    description: str = Field(..., min_length=3, max_length=255)
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    currency: str = "COP"
    
    expense_date: date
    due_date: Optional[date] = None
    
    attachment_url: Optional[str] = None
    notes: Optional[str] = None
    
    created_by: UUID
    
    @validator('due_date')
    def validate_due_date(cls, v, values):
        if v and 'expense_date' in values and v < values['expense_date']:
            raise ValueError('Due date cannot be before expense date')
        return v

class UpdateExpenseRequest(BaseModel):
    """Schema para actualizar gasto"""
    category: Optional[ExpenseCategoryEnum] = None
    description: Optional[str] = Field(None, min_length=3, max_length=255)
    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    
    due_date: Optional[date] = None
    notes: Optional[str] = None
    
    class Config:
        from_attributes = True

class ApproveExpenseRequest(BaseModel):
    """Schema para aprobar gasto"""
    approved_by: UUID

class RejectExpenseRequest(BaseModel):
    """Schema para rechazar gasto"""
    notes: Optional[str] = None

# Response Schemas
class ExpenseResponse(BaseModel):
    """Schema de respuesta para un gasto"""
    id: UUID
    organization_id: UUID
    condominium_id: UUID
    vendor_id: Optional[UUID]
    
    category: str
    description: str
    amount: Decimal
    currency: str
    
    expense_date: date
    due_date: Optional[date]
    paid_date: Optional[date]
    
    status: str
    payment_method: Optional[str]
    
    attachment_url: Optional[str]
    notes: Optional[str]
    
    created_by: UUID
    approved_by: Optional[UUID]
    
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
    version: int
    
    class Config:
        from_attributes = True

class ExpenseListResponse(BaseModel):
    """Schema para lista de gastos"""
    id: UUID
    description: str
    amount: Decimal
    expense_date: date
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ExpenseSummaryResponse(BaseModel):
    """Schema para resumen de gastos"""
    total_expenses: int
    total_amount: Decimal
    pending_amount: Decimal
    approved_amount: Decimal
    paid_amount: Decimal
    by_status: dict
    by_category: dict
    by_month: dict

class PaginatedExpenseResponse(BaseModel):
    """Schema para respuesta paginada"""
    data: list[ExpenseResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
