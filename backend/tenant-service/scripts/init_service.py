"""
Script de inicialización del Tenant Service
Uso: python -m scripts.init_service
"""
import os
import sys

# Agregar el directorio padre al PATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import engine, Base
from scripts.seed_roles import seed


def init_service():
    """Inicializar el servicio: crear tablas y sembar datos"""
    
    print("🔄 Inicializando NEXORA Tenant Service...\n")
    
    # Crear esquema
    print("📊 Creando esquema 'tenant' y tablas...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tablas creadas correctamente.\n")
    
    # Sembar datos iniciales
    print("🌱 Sembrando roles y permisos iniciales...")
    seed()
    print("✅ Datos iniciales creados.\n")
    
    print("🚀 Tenant Service inicializado exitosamente!")
    print("\n📡 Endpoints disponibles:")
    print("   - POST   /api/v1/tenants/organizations")
    print("   - GET    /api/v1/tenants/organizations")
    print("   - GET    /api/v1/tenants/organizations/{id}")
    print("   - PATCH  /api/v1/tenants/organizations/{id}")
    print("   - DELETE /api/v1/tenants/organizations/{id}")
    print("\n   - POST   /api/v1/tenants/condominiums")
    print("   - GET    /api/v1/tenants/condominiums")
    print("   - GET    /api/v1/tenants/condominiums/{id}")
    print("   - PATCH  /api/v1/tenants/condominiums/{id}")
    print("   - DELETE /api/v1/tenants/condominiums/{id}")
    print("\n📖 Documentación Swagger: http://localhost:8000/docs\n")


if __name__ == "__main__":
    init_service()
