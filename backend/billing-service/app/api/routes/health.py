"""
Health Check Route
FASE 5 - Billing Service
"""

from fastapi import APIRouter, Depends
from app.core.security import get_current_user, TokenData

router = APIRouter()

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "OK",
        "service": "Billing Service",
        "version": "1.0.0"
    }

@router.get("/health/live")
async def liveness_probe():
    """Liveness probe para Kubernetes"""
    return {"status": "alive"}

@router.get("/health/ready")
async def readiness_probe(current_user: TokenData = Depends(get_current_user)):
    """Readiness probe para Kubernetes (requiere auth)"""
    return {"status": "ready"}
