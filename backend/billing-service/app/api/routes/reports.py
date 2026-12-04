"""
Reports Routes - API Endpoints
FASE 5.5 - Billing Service
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user, TokenData
from app.services import ReportService

router = APIRouter()

@router.get("/financial-summary")
async def get_financial_summary(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener resumen financiero general"""
    try:
        from datetime import datetime
        
        service = ReportService(db)
        
        start = None
        end = None
        
        if start_date:
            start = datetime.fromisoformat(start_date).date()
        if end_date:
            end = datetime.fromisoformat(end_date).date()
        
        summary = service.get_financial_summary(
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

@router.get("/expenses")
async def get_expenses_report(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener reporte detallado de gastos"""
    try:
        from datetime import datetime
        
        service = ReportService(db)
        
        start = None
        end = None
        
        if start_date:
            start = datetime.fromisoformat(start_date).date()
        if end_date:
            end = datetime.fromisoformat(end_date).date()
        
        report = service.get_expense_report(
            current_user.organization_id,
            start_date=start,
            end_date=end
        )
        
        return {
            "data": report,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/payments")
async def get_payments_report(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener reporte detallado de pagos"""
    try:
        from datetime import datetime
        
        service = ReportService(db)
        
        start = None
        end = None
        
        if start_date:
            start = datetime.fromisoformat(start_date).date()
        if end_date:
            end = datetime.fromisoformat(end_date).date()
        
        report = service.get_payment_report(
            current_user.organization_id,
            start_date=start,
            end_date=end
        )
        
        return {
            "data": report,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/invoices")
async def get_invoices_report(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener reporte detallado de facturas"""
    try:
        from datetime import datetime
        
        service = ReportService(db)
        
        start = None
        end = None
        
        if start_date:
            start = datetime.fromisoformat(start_date).date()
        if end_date:
            end = datetime.fromisoformat(end_date).date()
        
        report = service.get_invoice_report(
            current_user.organization_id,
            start_date=start,
            end_date=end
        )
        
        return {
            "data": report,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/vendors/performance")
async def get_vendor_performance_report(
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener reporte de desempeño de proveedores"""
    try:
        from datetime import datetime
        
        service = ReportService(db)
        report = service.get_vendor_performance_report(current_user.organization_id)
        
        return {
            "data": report,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/cash-flow")
async def get_cash_flow_report(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener reporte de flujo de efectivo"""
    try:
        from datetime import datetime
        
        service = ReportService(db)
        
        start = None
        end = None
        
        if start_date:
            start = datetime.fromisoformat(start_date).date()
        if end_date:
            end = datetime.fromisoformat(end_date).date()
        
        report = service.get_cash_flow_report(
            current_user.organization_id,
            start_date=start,
            end_date=end
        )
        
        return {
            "data": report,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/audit-trail")
async def get_audit_trail(
    entity_type: Optional[str] = Query(None),
    entity_id: Optional[UUID] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener registro de auditoría"""
    try:
        service = ReportService(db)
        trail = service.get_audit_trail(
            current_user.organization_id,
            entity_type=entity_type,
            entity_id=entity_id,
            skip=skip,
            limit=limit
        )
        
        return {
            "data": trail,
            "total": len(trail),
            "skip": skip,
            "limit": limit
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
