"""
Payments Routes - API Endpoints
FASE 5.5 - Billing Service
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user, TokenData
from app.services import PaymentService
from app.schemas import (
    CreatePaymentRequest,
    UpdatePaymentRequest,
    MarkPaymentPaidRequest,
    PaymentResponse,
    PaginatedPaymentResponse,
)
from app.core.exceptions import ResourceNotFound, InvalidAmount

router = APIRouter()

@router.post("/", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment(
    request: CreatePaymentRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crear nuevo pago"""
    try:
        service = PaymentService(db)
        return service.create_payment(request, current_user.organization_id)
    except InvalidAmount as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=PaginatedPaymentResponse)
async def list_payments(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
    member_id: Optional[UUID] = Query(None),
    condominium_id: Optional[UUID] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar pagos con paginación y filtros"""
    try:
        service = PaymentService(db)
        payments, total = service.list_payments(
            current_user.organization_id,
            skip=skip,
            limit=limit,
            status=status,
            member_id=member_id,
            condominium_id=condominium_id
        )
        
        return PaginatedPaymentResponse(
            items=payments,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(
    payment_id: UUID,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener pago por ID"""
    try:
        service = PaymentService(db)
        return service.get_payment(payment_id, current_user.organization_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/{payment_id}", response_model=PaymentResponse)
async def update_payment(
    payment_id: UUID,
    request: UpdatePaymentRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar pago"""
    try:
        service = PaymentService(db)
        return service.update_payment(
            payment_id,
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

@router.delete("/{payment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_payment(
    payment_id: UUID,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar pago (soft delete)"""
    try:
        service = PaymentService(db)
        service.delete_payment(payment_id, current_user.organization_id, current_user.user_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{payment_id}/mark-paid", response_model=PaymentResponse)
async def mark_payment_as_paid(
    payment_id: UUID,
    request: MarkPaymentPaidRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Marcar pago como pagado"""
    try:
        service = PaymentService(db)
        return service.mark_payment_as_paid(
            payment_id,
            request,
            current_user.organization_id,
            current_user.user_id
        )
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{payment_id}/mark-failed", response_model=PaymentResponse)
async def mark_payment_as_failed(
    payment_id: UUID,
    reason: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Marcar pago como fallido"""
    try:
        service = PaymentService(db)
        return service.mark_payment_as_failed(
            payment_id,
            current_user.organization_id,
            current_user.user_id,
            reason
        )
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/pending", response_model=PaginatedPaymentResponse)
async def get_pending_payments(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener pagos pendientes"""
    try:
        service = PaymentService(db)
        payments, total = service.list_payments(
            current_user.organization_id,
            skip=skip,
            limit=limit,
            status="PENDING"
        )
        
        return PaginatedPaymentResponse(
            items=payments,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary/overview")
async def get_payments_summary(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener resumen de pagos"""
    try:
        from datetime import datetime
        
        service = PaymentService(db)
        
        start = None
        end = None
        
        if start_date:
            start = datetime.fromisoformat(start_date).date()
        if end_date:
            end = datetime.fromisoformat(end_date).date()
        
        summary = service.get_payment_summary(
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
