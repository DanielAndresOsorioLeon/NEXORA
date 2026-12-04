"""
Schemas de validación - Billing Service
FASE 5.3 - Backend Python/FastAPI
"""

from app.schemas.expense import (
    CreateExpenseRequest,
    UpdateExpenseRequest,
    ApproveExpenseRequest,
    RejectExpenseRequest,
    ExpenseResponse,
    ExpenseListResponse,
    ExpenseSummaryResponse,
    PaginatedExpenseResponse,
    ExpenseStatusEnum,
    ExpenseCategoryEnum,
)

from app.schemas.payment import (
    CreatePaymentRequest,
    UpdatePaymentRequest,
    MarkPaymentPaidRequest,
    PaymentResponse,
    PaymentListResponse,
    PaymentSummaryResponse,
    PaginatedPaymentResponse,
    PaymentStatusEnum,
)

from app.schemas.invoice import (
    CreateInvoiceRequest,
    UpdateInvoiceRequest,
    MarkInvoicePaidRequest,
    SendInvoiceRequest,
    InvoiceResponse,
    InvoiceListResponse,
    InvoiceSummaryResponse,
    PaginatedInvoiceResponse,
    InvoiceStatusEnum,
)

from app.schemas.vendor import (
    CreateVendorRequest,
    UpdateVendorRequest,
    VendorResponse,
    VendorListResponse,
    VendorSummaryResponse,
    PaginatedVendorResponse,
)

__all__ = [
    # Expense
    "CreateExpenseRequest",
    "UpdateExpenseRequest",
    "ApproveExpenseRequest",
    "RejectExpenseRequest",
    "ExpenseResponse",
    "ExpenseListResponse",
    "ExpenseSummaryResponse",
    "PaginatedExpenseResponse",
    "ExpenseStatusEnum",
    "ExpenseCategoryEnum",
    
    # Payment
    "CreatePaymentRequest",
    "UpdatePaymentRequest",
    "MarkPaymentPaidRequest",
    "PaymentResponse",
    "PaymentListResponse",
    "PaymentSummaryResponse",
    "PaginatedPaymentResponse",
    "PaymentStatusEnum",
    
    # Invoice
    "CreateInvoiceRequest",
    "UpdateInvoiceRequest",
    "MarkInvoicePaidRequest",
    "SendInvoiceRequest",
    "InvoiceResponse",
    "InvoiceListResponse",
    "InvoiceSummaryResponse",
    "PaginatedInvoiceResponse",
    "InvoiceStatusEnum",
    
    # Vendor
    "CreateVendorRequest",
    "UpdateVendorRequest",
    "VendorResponse",
    "VendorListResponse",
    "VendorSummaryResponse",
    "PaginatedVendorResponse",
]
