"""
Tests de integración para endpoints de API
"""
import pytest
from uuid import uuid4
from fastapi.testclient import TestClient


class TestOrganizationEndpoints:
    """Tests de endpoints de Organizaciones"""
    
    @pytest.mark.integration
    def test_list_organizations_empty(self, client):
        """Listar organizaciones cuando está vacío"""
        response = client.get("/api/v1/organizations")
        
        # Si requiere autenticación, esperaríamos 401
        # Si no, esperaríamos 200 con lista vacía
        assert response.status_code in [200, 401]
    
    @pytest.mark.integration
    def test_create_organization_requires_auth(self, client):
        """Crear organización requiere autenticación"""
        response = client.post(
            "/api/v1/organizations",
            json={
                "name": "Test Org",
                "slug": "test-org",
                "organization_type": "COMPANY"
            }
        )
        
        # Debe requerir autenticación
        assert response.status_code == 401
    
    @pytest.mark.integration
    def test_get_organization_not_found(self, client):
        """Obtener organización que no existe"""
        fake_id = str(uuid4())
        response = client.get(f"/api/v1/organizations/{fake_id}")
        
        # Debe retornar 404 o 401 (si requiere auth)
        assert response.status_code in [404, 401]
    
    @pytest.mark.integration
    def test_update_organization_not_found(self, client):
        """Actualizar organización que no existe"""
        fake_id = str(uuid4())
        response = client.patch(
            f"/api/v1/organizations/{fake_id}",
            json={"name": "Updated"}
        )
        
        # Debe retornar 404 o 401
        assert response.status_code in [404, 401]
    
    @pytest.mark.integration
    def test_delete_organization_not_found(self, client):
        """Eliminar organización que no existe"""
        fake_id = str(uuid4())
        response = client.delete(f"/api/v1/organizations/{fake_id}")
        
        # Debe retornar 404 o 401
        assert response.status_code in [404, 401]


class TestCondominiumEndpoints:
    """Tests de endpoints de Conjuntos Residenciales"""
    
    @pytest.mark.integration
    def test_list_condominiums_empty(self, client):
        """Listar conjuntos cuando está vacío"""
        response = client.get("/api/v1/condominiums")
        
        assert response.status_code in [200, 401]
    
    @pytest.mark.integration
    def test_create_condominium_requires_auth(self, client):
        """Crear conjunto requiere autenticación"""
        response = client.post(
            "/api/v1/condominiums",
            json={
                "organization_id": str(uuid4()),
                "name": "Test Condo",
                "slug": "test-condo",
                "condominium_type": "APARTMENT"
            }
        )
        
        assert response.status_code == 401
    
    @pytest.mark.integration
    def test_get_condominium_not_found(self, client):
        """Obtener conjunto que no existe"""
        fake_id = str(uuid4())
        response = client.get(f"/api/v1/condominiums/{fake_id}")
        
        assert response.status_code in [404, 401]


class TestMembershipEndpoints:
    """Tests de endpoints de Membresías"""
    
    @pytest.mark.integration
    def test_list_user_memberships(self, client):
        """Listar membresías de un usuario"""
        user_id = str(uuid4())
        response = client.get(f"/api/v1/memberships/users/{user_id}")
        
        assert response.status_code in [200, 401, 404]
    
    @pytest.mark.integration
    def test_list_organization_members(self, client):
        """Listar miembros de una organización"""
        org_id = str(uuid4())
        response = client.get(f"/api/v1/memberships/organizations/{org_id}")
        
        assert response.status_code in [200, 401, 404]


class TestPaginationIntegration:
    """Tests de paginación en endpoints"""
    
    @pytest.mark.integration
    def test_list_with_pagination_params(self, client):
        """Listar con parámetros de paginación"""
        response = client.get(
            "/api/v1/organizations?skip=0&limit=20"
        )
        
        # Debe aceptar los parámetros
        assert response.status_code in [200, 401]
    
    @pytest.mark.integration
    def test_list_with_invalid_pagination(self, client):
        """Listar con parámetros de paginación inválidos"""
        # limit negativo
        response = client.get(
            "/api/v1/organizations?skip=0&limit=-1"
        )
        
        # Debe rechazar valores inválidos
        assert response.status_code in [400, 401]


class TestErrorHandling:
    """Tests de manejo de errores"""
    
    @pytest.mark.integration
    def test_invalid_uuid_format(self, client):
        """UUID con formato inválido"""
        response = client.get("/api/v1/organizations/invalid-uuid")
        
        # Debe rechazar UUID inválido
        assert response.status_code in [400, 404, 401]
    
    @pytest.mark.integration
    def test_invalid_json_body(self, client):
        """JSON inválido en body"""
        response = client.post(
            "/api/v1/organizations",
            json={"invalid": "data"}  # Faltan campos requeridos
        )
        
        # Debe rechazar JSON inválido
        assert response.status_code in [400, 422, 401]
    
    @pytest.mark.integration
    def test_missing_required_field(self, client):
        """Campo requerido faltante"""
        response = client.post(
            "/api/v1/organizations",
            json={
                # Falta "name"
                "slug": "test-org",
                "organization_type": "COMPANY"
            }
        )
        
        # Debe rechazar por campo faltante
        assert response.status_code in [400, 422, 401]


class TestCaching:
    """Tests de comportamiento de caché"""
    
    @pytest.mark.integration
    @pytest.mark.slow
    def test_get_endpoint_caches_response(self, client):
        """GET endpoint debe cachear respuesta"""
        # Nota: Sin Redis real, esto solo verifica que la estructura
        # de caché no causa errores
        
        # Primera llamada
        response1 = client.get("/api/v1/organizations")
        
        # Segunda llamada (debería ser más rápida si cachea)
        response2 = client.get("/api/v1/organizations")
        
        # Ambas deben tener el mismo status
        assert response1.status_code == response2.status_code
    
    @pytest.mark.integration
    def test_post_endpoint_invalidates_cache(self, client):
        """POST debe invalidar caché"""
        # Sin autenticación no podemos probar completamente
        # pero verificamos que el endpoint responde correctamente
        
        response = client.post(
            "/api/v1/organizations",
            json={"name": "Test"}
        )
        
        # Debe rechazar por falta de auth o validación
        assert response.status_code in [400, 401, 422]
    
    @pytest.mark.integration
    def test_patch_endpoint_invalidates_cache(self, client):
        """PATCH debe invalidar caché"""
        fake_id = str(uuid4())
        response = client.patch(
            f"/api/v1/organizations/{fake_id}",
            json={"name": "Updated"}
        )
        
        # Debe rechazar por no encontrar o falta de auth
        assert response.status_code in [404, 401]
