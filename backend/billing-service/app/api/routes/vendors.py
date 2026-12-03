"""
Vendors Routes - Stubs
FASE 5.5 - Billing Service
"""

from fastapi import APIRouter, Depends
from app.core.security import get_current_user, TokenData

router = APIRouter()

@router.post("/")
async def create_vendor(current_user: TokenData = Depends(get_current_user)):
    """Crear proveedor - COMPLETAR EN FASE 5.5"""
    return {"message": "Create vendor - TODO"}

@router.get("/")
async def list_vendors(current_user: TokenData = Depends(get_current_user)):
    """Listar proveedores - COMPLETAR EN FASE 5.5"""
    return {"message": "List vendors - TODO"}

@router.get("/{vendor_id}")
async def get_vendor(vendor_id: str, current_user: TokenData = Depends(get_current_user)):
    """Obtener proveedor - COMPLETAR EN FASE 5.5"""
    return {"message": f"Get vendor {vendor_id} - TODO"}

@router.patch("/{vendor_id}")
async def update_vendor(vendor_id: str, current_user: TokenData = Depends(get_current_user)):
    """Actualizar proveedor - COMPLETAR EN FASE 5.5"""
    return {"message": f"Update vendor {vendor_id} - TODO"}

@router.delete("/{vendor_id}")
async def delete_vendor(vendor_id: str, current_user: TokenData = Depends(get_current_user)):
    """Eliminar proveedor - COMPLETAR EN FASE 5.5"""
    return {"message": f"Delete vendor {vendor_id} - TODO"}
