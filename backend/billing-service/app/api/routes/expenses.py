"""
Expenses Routes - Stubs
FASE 5.5 - Billing Service
"""

from fastapi import APIRouter, Depends
from app.core.security import get_current_user, TokenData

router = APIRouter()

@router.post("/")
async def create_expense(current_user: TokenData = Depends(get_current_user)):
    """Crear gasto - COMPLETAR EN FASE 5.5"""
    return {"message": "Create expense - TODO"}

@router.get("/")
async def list_expenses(current_user: TokenData = Depends(get_current_user)):
    """Listar gastos - COMPLETAR EN FASE 5.5"""
    return {"message": "List expenses - TODO"}

@router.get("/{expense_id}")
async def get_expense(expense_id: str, current_user: TokenData = Depends(get_current_user)):
    """Obtener gasto - COMPLETAR EN FASE 5.5"""
    return {"message": f"Get expense {expense_id} - TODO"}

@router.patch("/{expense_id}")
async def update_expense(expense_id: str, current_user: TokenData = Depends(get_current_user)):
    """Actualizar gasto - COMPLETAR EN FASE 5.5"""
    return {"message": f"Update expense {expense_id} - TODO"}

@router.delete("/{expense_id}")
async def delete_expense(expense_id: str, current_user: TokenData = Depends(get_current_user)):
    """Eliminar gasto - COMPLETAR EN FASE 5.5"""
    return {"message": f"Delete expense {expense_id} - TODO"}

@router.post("/{expense_id}/approve")
async def approve_expense(expense_id: str, current_user: TokenData = Depends(get_current_user)):
    """Aprobar gasto - COMPLETAR EN FASE 5.5"""
    return {"message": f"Approve expense {expense_id} - TODO"}

@router.get("/summary")
async def get_expenses_summary(current_user: TokenData = Depends(get_current_user)):
    """Resumen de gastos - COMPLETAR EN FASE 5.5"""
    return {"message": "Expenses summary - TODO"}
