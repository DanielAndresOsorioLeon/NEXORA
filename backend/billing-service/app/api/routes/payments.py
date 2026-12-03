"""
Payments Routes - Stubs
FASE 5.5 - Billing Service
"""

from fastapi import APIRouter, Depends
from app.core.security import get_current_user, TokenData

router = APIRouter()

@router.post("/")
async def create_payment(current_user: TokenData = Depends(get_current_user)):
    """Crear pago - COMPLETAR EN FASE 5.5"""
    return {"message": "Create payment - TODO"}

@router.get("/")
async def list_payments(current_user: TokenData = Depends(get_current_user)):
    """Listar pagos - COMPLETAR EN FASE 5.5"""
    return {"message": "List payments - TODO"}

@router.get("/{payment_id}")
async def get_payment(payment_id: str, current_user: TokenData = Depends(get_current_user)):
    """Obtener pago - COMPLETAR EN FASE 5.5"""
    return {"message": f"Get payment {payment_id} - TODO"}

@router.patch("/{payment_id}")
async def update_payment(payment_id: str, current_user: TokenData = Depends(get_current_user)):
    """Actualizar pago - COMPLETAR EN FASE 5.5"""
    return {"message": f"Update payment {payment_id} - TODO"}

@router.delete("/{payment_id}")
async def delete_payment(payment_id: str, current_user: TokenData = Depends(get_current_user)):
    """Eliminar pago - COMPLETAR EN FASE 5.5"""
    return {"message": f"Delete payment {payment_id} - TODO"}

@router.post("/{payment_id}/mark-paid")
async def mark_payment_as_paid(payment_id: str, current_user: TokenData = Depends(get_current_user)):
    """Marcar pago como pagado - COMPLETAR EN FASE 5.5"""
    return {"message": f"Mark payment {payment_id} as paid - TODO"}

@router.get("/pending")
async def get_pending_payments(current_user: TokenData = Depends(get_current_user)):
    """Pagos pendientes - COMPLETAR EN FASE 5.5"""
    return {"message": "Pending payments - TODO"}
