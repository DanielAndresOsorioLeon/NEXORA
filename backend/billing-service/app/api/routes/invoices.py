"""
Invoices Routes - API Endpoints
FASE 5.5 - Billing Service
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user, TokenData
from app.services import InvoiceService
from app.schemas import (
    CreateInvoiceRequest,
    UpdateInvoiceRequest,
    MarkInvoicePaidRequest,
    SendInvoiceRequest,
    InvoiceResponse,
    PaginatedInvoiceResponse,
)
from app.core.exceptions import ResourceNotFound, InvalidAmount

router = APIRouter()

@router.post("/", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
async def create_invoice(
    request: CreateInvoiceRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crear nueva factura"""
    try:
        service = InvoiceService(db)
        return service.create_invoice(request, current_user.organization_id)
    except InvalidAmount as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=PaginatedInvoiceResponse)
async def list_invoices(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
    member_id: Optional[UUID] = Query(None),
    condominium_id: Optional[UUID] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar facturas con paginación y filtros"""
    try:
        service = InvoiceService(db)
        invoices, total = service.list_invoices(
            current_user.organization_id,
            skip=skip,
            limit=limit,
            status=status,
            member_id=member_id,
            condominium_id=condominium_id
        )
        
        return PaginatedInvoiceResponse(
            items=invoices,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(
    invoice_id: UUID,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener factura por ID"""
    try:
        service = InvoiceService(db)
        return service.get_invoice(invoice_id, current_user.organization_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/number/{invoice_number}", response_model=InvoiceResponse)
async def get_invoice_by_number(
    invoice_number: str,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener factura por número"""
    try:
        service = InvoiceService(db)
        return service.get_invoice_by_number(invoice_number, current_user.organization_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/{invoice_id}", response_model=InvoiceResponse)
async def update_invoice(
    invoice_id: UUID,
    request: UpdateInvoiceRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar factura"""
    try:
        service = InvoiceService(db)
        return service.update_invoice(
            invoice_id,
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

@router.delete("/{invoice_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_invoice(
    invoice_id: UUID,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar factura (soft delete)"""
    try:
        service = InvoiceService(db)
        service.delete_invoice(invoice_id, current_user.organization_id, current_user.user_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{invoice_id}/send", response_model=InvoiceResponse)
async def send_invoice(
    invoice_id: UUID,
    request: SendInvoiceRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Enviar factura por email"""
    try:
        service = InvoiceService(db)
        return service.send_invoice(
            invoice_id,
            request,
            current_user.organization_id,
            current_user.user_id
        )
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{invoice_id}/mark-paid", response_model=InvoiceResponse)
async def mark_invoice_as_paid(
    invoice_id: UUID,
    request: MarkInvoicePaidRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Marcar factura como pagada"""
    try:
        service = InvoiceService(db)
        return service.mark_invoice_as_paid(
            invoice_id,
            request,
            current_user.organization_id,
            current_user.user_id
        )
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{invoice_id}/void", response_model=InvoiceResponse)
async def void_invoice(
    invoice_id: UUID,
    reason: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Anular factura"""
    try:
        service = InvoiceService(db)
        return service.void_invoice(
            invoice_id,
            current_user.organization_id,
            current_user.user_id,
            reason
        )
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary/overview")
async def get_invoices_summary(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener resumen de facturas"""
    try:
        from datetime import datetime
        
        service = InvoiceService(db)
        
        start = None
        end = None
        
        if start_date:
            start = datetime.fromisoformat(start_date).date()
        if end_date:
            end = datetime.fromisoformat(end_date).date()
        
        summary = service.get_invoice_summary(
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
