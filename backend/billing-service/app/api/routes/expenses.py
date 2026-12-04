"""
Expenses Routes - API Endpoints
FASE 5.5 - Billing Service
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user, TokenData, require_role
from app.services import ExpenseService
from app.schemas import (
    CreateExpenseRequest,
    UpdateExpenseRequest,
    ApproveExpenseRequest,
    RejectExpenseRequest,
    ExpenseResponse,
    PaginatedExpenseResponse,
)
from app.core.exceptions import ResourceNotFound, InvalidAmount

router = APIRouter()

@router.post("/", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
async def create_expense(
    request: CreateExpenseRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crear nuevo gasto"""
    try:
        service = ExpenseService(db)
        return service.create_expense(request, current_user.organization_id)
    except InvalidAmount as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=PaginatedExpenseResponse)
async def list_expenses(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar gastos con paginación y filtros"""
    try:
        service = ExpenseService(db)
        expenses, total = service.list_expenses(
            current_user.organization_id,
            skip=skip,
            limit=limit,
            status=status,
            category=category
        )
        
        return PaginatedExpenseResponse(
            items=expenses,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{expense_id}", response_model=ExpenseResponse)
async def get_expense(
    expense_id: UUID,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener gasto por ID"""
    try:
        service = ExpenseService(db)
        return service.get_expense(expense_id, current_user.organization_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: UUID,
    request: UpdateExpenseRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar gasto"""
    try:
        service = ExpenseService(db)
        return service.update_expense(
            expense_id,
            request,
            current_user.organization_id,
            current_user.user_id
        )
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except InvalidAmount as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(
    expense_id: UUID,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar gasto (soft delete)"""
    try:
        service = ExpenseService(db)
        service.delete_expense(expense_id, current_user.organization_id, current_user.user_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{expense_id}/approve", response_model=ExpenseResponse)
async def approve_expense(
    expense_id: UUID,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Aprobar gasto"""
    # Requerir rol ADMIN o ACCOUNTANT
    if current_user.role not in ["SUPER_ADMIN", "ADMIN", "ACCOUNTANT"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    try:
        service = ExpenseService(db)
        return service.approve_expense(expense_id, current_user.organization_id, current_user.user_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{expense_id}/reject", response_model=ExpenseResponse)
async def reject_expense(
    expense_id: UUID,
    request: RejectExpenseRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Rechazar gasto"""
    # Requerir rol ADMIN o ACCOUNTANT
    if current_user.role not in ["SUPER_ADMIN", "ADMIN", "ACCOUNTANT"]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    
    try:
        service = ExpenseService(db)
        return service.reject_expense(
            expense_id,
            current_user.organization_id,
            current_user.user_id,
            request.notes if request else None
        )
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary/overview")
async def get_expenses_summary(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener resumen de gastos"""
    try:
        from datetime import datetime
        
        service = ExpenseService(db)
        
        start = None
        end = None
        
        if start_date:
            start = datetime.fromisoformat(start_date).date()
        if end_date:
            end = datetime.fromisoformat(end_date).date()
        
        summary = service.get_expense_summary(
            current_user.organization_id,
            start_date=start,
            end_date=end
        )
        
        return {
            "data": summary,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
