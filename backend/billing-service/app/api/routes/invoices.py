"""
Invoices Routes - Stubs
FASE 5.5 - Billing Service
"""

from fastapi import APIRouter, Depends
from app.core.security import get_current_user, TokenData

router = APIRouter()

@router.post("/")
async def create_invoice(current_user: TokenData = Depends(get_current_user)):
    """Crear factura - COMPLETAR EN FASE 5.5"""
    return {"message": "Create invoice - TODO"}

@router.get("/")
async def list_invoices(current_user: TokenData = Depends(get_current_user)):
    """Listar facturas - COMPLETAR EN FASE 5.5"""
    return {"message": "List invoices - TODO"}

@router.get("/{invoice_id}")
async def get_invoice(invoice_id: str, current_user: TokenData = Depends(get_current_user)):
    """Obtener factura - COMPLETAR EN FASE 5.5"""
    return {"message": f"Get invoice {invoice_id} - TODO"}

@router.patch("/{invoice_id}")
async def update_invoice(invoice_id: str, current_user: TokenData = Depends(get_current_user)):
    """Actualizar factura - COMPLETAR EN FASE 5.5"""
    return {"message": f"Update invoice {invoice_id} - TODO"}

@router.delete("/{invoice_id}")
async def delete_invoice(invoice_id: str, current_user: TokenData = Depends(get_current_user)):
    """Eliminar factura - COMPLETAR EN FASE 5.5"""
    return {"message": f"Delete invoice {invoice_id} - TODO"}

@router.get("/{invoice_id}/pdf")
async def download_invoice_pdf(invoice_id: str, current_user: TokenData = Depends(get_current_user)):
    """Descargar PDF de factura - COMPLETAR EN FASE 5.5"""
    return {"message": f"Download invoice {invoice_id} PDF - TODO"}

@router.post("/{invoice_id}/send")
async def send_invoice(invoice_id: str, current_user: TokenData = Depends(get_current_user)):
    """Enviar factura por email - COMPLETAR EN FASE 5.5"""
    return {"message": f"Send invoice {invoice_id} - TODO"}

@router.get("/summary")
async def get_invoices_summary(current_user: TokenData = Depends(get_current_user)):
    """Resumen de facturas - COMPLETAR EN FASE 5.5"""
    return {"message": "Invoices summary - TODO"}
