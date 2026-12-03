"""
Routes stubs - será completado en FASE 5.5
FASE 5 - Billing Service
"""

from fastapi import APIRouter

# Expenses
router = APIRouter()

@router.get("/")
async def list_expenses():
    """Listar gastos - COMPLETAR EN FASE 5.5"""
    return {"message": "List expenses endpoint - TODO"}

# Payments
payments_router = APIRouter()

@payments_router.get("/")
async def list_payments():
    """Listar pagos - COMPLETAR EN FASE 5.5"""
    return {"message": "List payments endpoint - TODO"}

# Invoices
invoices_router = APIRouter()

@invoices_router.get("/")
async def list_invoices():
    """Listar facturas - COMPLETAR EN FASE 5.5"""
    return {"message": "List invoices endpoint - TODO"}

# Vendors
vendors_router = APIRouter()

@vendors_router.get("/")
async def list_vendors():
    """Listar proveedores - COMPLETAR EN FASE 5.5"""
    return {"message": "List vendors endpoint - TODO"}

# Reports
reports_router = APIRouter()

@reports_router.get("/summary")
async def get_reports_summary():
    """Resumen de reportes - COMPLETAR EN FASE 5.5"""
    return {"message": "Reports summary - TODO"}
