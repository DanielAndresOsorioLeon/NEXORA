"""
Vendors Routes - API Endpoints
FASE 5.5 - Billing Service
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user, TokenData
from app.services import VendorService
from app.schemas import (
    CreateVendorRequest,
    UpdateVendorRequest,
    VendorResponse,
    PaginatedVendorResponse,
)
from app.core.exceptions import ResourceNotFound

router = APIRouter()

@router.post("/", response_model=VendorResponse, status_code=status.HTTP_201_CREATED)
async def create_vendor(
    request: CreateVendorRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crear nuevo proveedor"""
    try:
        service = VendorService(db)
        return service.create_vendor(request, current_user.organization_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=PaginatedVendorResponse)
async def list_vendors(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    is_active: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Listar proveedores con paginación y filtros"""
    try:
        service = VendorService(db)
        vendors, total = service.list_vendors(
            current_user.organization_id,
            skip=skip,
            limit=limit,
            is_active=is_active,
            search=search
        )
        
        return PaginatedVendorResponse(
            items=vendors,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{vendor_id}", response_model=VendorResponse)
async def get_vendor(
    vendor_id: UUID,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener proveedor por ID"""
    try:
        service = VendorService(db)
        return service.get_vendor(vendor_id, current_user.organization_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/rfc/{rfc}", response_model=VendorResponse)
async def get_vendor_by_rfc(
    rfc: str,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener proveedor por RFC"""
    try:
        service = VendorService(db)
        return service.get_vendor_by_rfc(rfc, current_user.organization_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/{vendor_id}", response_model=VendorResponse)
async def update_vendor(
    vendor_id: UUID,
    request: UpdateVendorRequest,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Actualizar proveedor"""
    try:
        service = VendorService(db)
        return service.update_vendor(
            vendor_id,
            request,
            current_user.organization_id,
            current_user.user_id
        )
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{vendor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_vendor(
    vendor_id: UUID,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar proveedor (soft delete)"""
    try:
        service = VendorService(db)
        service.delete_vendor(vendor_id, current_user.organization_id, current_user.user_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{vendor_id}/activate", response_model=VendorResponse)
async def activate_vendor(
    vendor_id: UUID,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Activar proveedor"""
    try:
        service = VendorService(db)
        return service.activate_vendor(vendor_id, current_user.organization_id, current_user.user_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{vendor_id}/deactivate", response_model=VendorResponse)
async def deactivate_vendor(
    vendor_id: UUID,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Desactivar proveedor"""
    try:
        service = VendorService(db)
        return service.deactivate_vendor(vendor_id, current_user.organization_id, current_user.user_id)
    except ResourceNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary/overview")
async def get_vendors_summary(
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener resumen de proveedores"""
    try:
        from datetime import datetime
        
        service = VendorService(db)
        summary = service.get_vendor_summary(current_user.organization_id)
        
        return {
            "data": summary,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
