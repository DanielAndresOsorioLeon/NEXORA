"""
Aplicación principal del Tenant Service
"""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import settings
from app.core.cache import get_cache_manager
from app.api.v1 import organizations, condominiums, memberships

logger = logging.getLogger(__name__)

# Crear aplicación FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    description="Servicio de gestión de tenants (organizaciones y conjuntos)",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
)

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware de hosts confiables
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "tenant-service"]
)


@app.on_event("startup")
async def startup_event():
    """
    Inicialización al inicio del servidor
    """
    # Inicializar caché Redis
    redis_url = getattr(settings, "REDIS_URL", "redis://localhost:6379")
    cache = get_cache_manager(redis_url)
    
    if cache.available:
        logger.info("✅ Redis caché inicializado correctamente")
    else:
        logger.warning("⚠️ Redis no disponible. Continuando sin caché.")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Limpieza al apagar el servidor
    """
    logger.info("👋 Tenant Service cerrado")


@app.get("/health", tags=["health"])
def health_check():
    """
    Verificar que el servicio está disponible
    """
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV
    }


# Incluir routers
app.include_router(
    organizations.router,
    prefix="/api/v1/tenants"
)

app.include_router(
    condominiums.router,
    prefix="/api/v1/tenants"
)

app.include_router(
    memberships.router,
    prefix="/api/v1/tenants"
)


@app.get("/api/v1/tenants", tags=["root"])
def root():
    """
    Endpoint raíz del servicio
    """
    return {
        "service": settings.APP_NAME,
        "version": "1.0.0",
        "docs_url": "/api/v1/tenants/docs",
        "openapi_url": "/api/v1/tenants/openapi.json"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
