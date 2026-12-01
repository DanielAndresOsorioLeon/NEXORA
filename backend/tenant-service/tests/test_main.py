"""
Tests básicos del Tenant Service
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.database import Base, get_db_session
from app.core.config import settings


# Base de datos de prueba en memoria
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db_session] = override_get_db

Base.metadata.create_all(bind=engine)

client = TestClient(app)


class TestHealthCheck:
    """Pruebas de verificación de salud del servicio"""
    
    def test_health_check(self):
        """Verificar que el servicio está disponible"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
    
    def test_root_endpoint(self):
        """Verificar endpoint raíz"""
        response = client.get("/api/v1/tenants")
        assert response.status_code == 200
        assert "service" in response.json()
        assert "docs_url" in response.json()


class TestOrganizations:
    """Pruebas de Organizaciones"""
    
    def test_list_empty_organizations(self):
        """Listar organizaciones cuando está vacío"""
        response = client.get("/api/v1/tenants/organizations")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_create_organization(self):
        """Crear una organización"""
        response = client.post(
            "/api/v1/tenants/organizations",
            json={
                "name": "Test Organization",
                "slug": "test-org",
                "description": "Organización de prueba",
                "organization_type": "COMPANY",
                "nit": "123456789",
                "contact_email": "test@org.com",
                "contact_phone": "+57 1 1234567"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Organization"
        assert data["slug"] == "test-org"
        assert data["is_active"] is True
    
    def test_get_organization(self):
        """Obtener una organización por ID"""
        # Crear primero
        create_response = client.post(
            "/api/v1/tenants/organizations",
            json={
                "name": "Test Org 2",
                "slug": "test-org-2",
                "organization_type": "COMPANY"
            }
        )
        org_id = create_response.json()["id"]
        
        # Obtener
        response = client.get(f"/api/v1/tenants/organizations/{org_id}")
        assert response.status_code == 200
        assert response.json()["id"] == org_id
    
    def test_update_organization(self):
        """Actualizar una organización"""
        # Crear
        create_response = client.post(
            "/api/v1/tenants/organizations",
            json={
                "name": "Original Name",
                "slug": "original-slug",
                "organization_type": "COMPANY"
            }
        )
        org_id = create_response.json()["id"]
        
        # Actualizar
        response = client.patch(
            f"/api/v1/tenants/organizations/{org_id}",
            json={"name": "Updated Name"}
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Name"


class TestCondominiums:
    """Pruebas de Conjuntos Residenciales"""
    
    def test_list_condominiums(self):
        """Listar conjuntos cuando está vacío"""
        response = client.get("/api/v1/tenants/condominiums")
        assert response.status_code == 200
    
    def test_create_condominium_no_organization(self):
        """Intentar crear conjunto sin organización válida"""
        response = client.post(
            "/api/v1/tenants/condominiums",
            json={
                "organization_id": "00000000-0000-0000-0000-000000000000",
                "name": "Test Condo",
                "slug": "test-condo",
                "condominium_type": "APARTMENT"
            }
        )
        assert response.status_code == 404


class TestMemberships:
    """Pruebas de Membresías"""
    
    def test_list_user_organizations(self):
        """Listar membresías de un usuario"""
        user_id = "00000000-0000-0000-0000-000000000001"
        response = client.get(f"/api/v1/tenants/memberships/organizations/{user_id}")
        assert response.status_code == 200
        assert response.json() == []


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
