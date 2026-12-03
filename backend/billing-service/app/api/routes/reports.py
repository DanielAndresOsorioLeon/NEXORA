"""
Reports Routes - Stubs
FASE 5.5 - Billing Service
"""

from fastapi import APIRouter, Depends
from app.core.security import get_current_user, TokenData

router = APIRouter()

@router.get("/expenses-summary")
async def get_expenses_summary(current_user: TokenData = Depends(get_current_user)):
    """Resumen de gastos (mes/año) - COMPLETAR EN FASE 5.5"""
    return {"message": "Expenses summary - TODO"}

@router.get("/payments-summary")
async def get_payments_summary(current_user: TokenData = Depends(get_current_user)):
    """Resumen de pagos recaudados - COMPLETAR EN FASE 5.5"""
    return {"message": "Payments summary - TODO"}

@router.get("/cash-flow")
async def get_cash_flow(current_user: TokenData = Depends(get_current_user)):
    """Flujo de caja - COMPLETAR EN FASE 5.5"""
    return {"message": "Cash flow - TODO"}

@router.get("/outstanding")
async def get_outstanding_payments(current_user: TokenData = Depends(get_current_user)):
    """Pagos pendientes - COMPLETAR EN FASE 5.5"""
    return {"message": "Outstanding payments - TODO"}

@router.get("/invoices-aging")
async def get_invoices_aging(current_user: TokenData = Depends(get_current_user)):
    """Envejecimiento de facturas - COMPLETAR EN FASE 5.5"""
    return {"message": "Invoices aging - TODO"}

@router.get("/export")
async def export_reports(current_user: TokenData = Depends(get_current_user)):
    """Exportar reportes (CSV/Excel) - COMPLETAR EN FASE 5.5"""
    return {"message": "Export reports - TODO"}
