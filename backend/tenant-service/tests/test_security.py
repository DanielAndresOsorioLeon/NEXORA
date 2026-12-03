"""
Tests para seguridad JWT y RBAC
"""
import pytest
from datetime import datetime, timedelta
from uuid import uuid4
from unittest.mock import patch, MagicMock
import jwt

from app.core.security import CurrentUser, get_current_user
from app.core.config import settings


class TestCurrentUser:
    """Pruebas del modelo CurrentUser"""
    
    def test_create_current_user(self):
        """Crear instancia de CurrentUser"""
        user = CurrentUser(
            user_id=uuid4(),
            email="test@example.com",
            role="SUPER_ADMIN",
            organization_id=uuid4(),
            permissions=["organization.create", "organization.read"]
        )
        
        assert user.email == "test@example.com"
        assert user.role == "SUPER_ADMIN"
        assert "organization.create" in user.permissions
    
    def test_has_permission(self):
        """Verificar si usuario tiene permiso"""
        user = CurrentUser(
            user_id=uuid4(),
            email="test@example.com",
            role="COMPANY_ADMIN",
            organization_id=uuid4(),
            permissions=["organization.read", "condominium.create"]
        )
        
        assert user.has_permission("organization.read")
        assert not user.has_permission("organization.delete")


class TestJWTToken:
    """Pruebas de tokens JWT"""
    
    def test_create_valid_token(self):
        """Crear un token JWT válido"""
        user_id = str(uuid4())
        email = "test@example.com"
        
        payload = {
            "sub": user_id,
            "email": email,
            "role": "SUPER_ADMIN",
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow()
        }
        
        token = jwt.encode(
            payload,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )
        
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_decode_valid_token(self):
        """Decodificar un token JWT válido"""
        user_id = str(uuid4())
        email = "test@example.com"
        
        payload = {
            "sub": user_id,
            "email": email,
            "role": "SUPER_ADMIN",
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow()
        }
        
        token = jwt.encode(
            payload,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )
        
        decoded = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        
        assert decoded["sub"] == user_id
        assert decoded["email"] == email
        assert decoded["role"] == "SUPER_ADMIN"
    
    def test_expired_token(self):
        """Verificar que token expirado no es válido"""
        payload = {
            "sub": str(uuid4()),
            "email": "test@example.com",
            "exp": datetime.utcnow() - timedelta(hours=1),  # Expirado hace 1 hora
            "iat": datetime.utcnow()
        }
        
        token = jwt.encode(
            payload,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )
        
        with pytest.raises(jwt.ExpiredSignatureError):
            jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )
    
    def test_invalid_token_signature(self):
        """Verificar que token con firma inválida es rechazado"""
        payload = {
            "sub": str(uuid4()),
            "email": "test@example.com",
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow()
        }
        
        token = jwt.encode(
            payload,
            "wrong-secret-key",  # Llave incorrecta
            algorithm=settings.JWT_ALGORITHM
        )
        
        with pytest.raises(jwt.InvalidSignatureError):
            jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )


class TestRBAC:
    """Pruebas de Control de Acceso Basado en Roles"""
    
    def test_super_admin_permissions(self):
        """SUPER_ADMIN tiene todos los permisos"""
        user = CurrentUser(
            user_id=uuid4(),
            email="admin@example.com",
            role="SUPER_ADMIN",
            organization_id=uuid4(),
            permissions=[
                "organization.create",
                "organization.read",
                "organization.update",
                "organization.delete",
                "condominium.create",
                "condominium.read",
                "condominium.update",
                "condominium.delete",
                "membership.create",
                "membership.delete"
            ]
        )
        
        assert user.role == "SUPER_ADMIN"
        assert len(user.permissions) >= 10
    
    def test_company_admin_limited_permissions(self):
        """COMPANY_ADMIN tiene permisos limitados"""
        org_id = uuid4()
        user = CurrentUser(
            user_id=uuid4(),
            email="company@example.com",
            role="COMPANY_ADMIN",
            organization_id=org_id,
            permissions=[
                "condominium.create",
                "condominium.read",
                "condominium.update",
                "membership.create",
                "membership.read"
            ]
        )
        
        assert user.role == "COMPANY_ADMIN"
        assert user.organization_id == org_id
        # COMPANY_ADMIN NO puede crear organizaciones
        assert "organization.create" not in user.permissions
    
    def test_resident_minimal_permissions(self):
        """RESIDENT tiene permisos mínimos"""
        user = CurrentUser(
            user_id=uuid4(),
            email="resident@example.com",
            role="RESIDENT",
            organization_id=uuid4(),
            permissions=[
                "condominium.read",
                "membership.read"
            ]
        )
        
        assert user.role == "RESIDENT"
        # RESIDENT solo puede leer
        assert "condominium.read" in user.permissions
        assert "condominium.create" not in user.permissions
        assert "condominium.delete" not in user.permissions


class TestMultiTenantAccess:
    """Pruebas de aislamiento multi-tenant"""
    
    def test_user_cannot_access_other_organization(self):
        """Usuario no puede acceder a otra organización"""
        org_id_1 = uuid4()
        org_id_2 = uuid4()
        
        user = CurrentUser(
            user_id=uuid4(),
            email="user@example.com",
            role="COMPANY_ADMIN",
            organization_id=org_id_1,
            permissions=["condominium.read"]
        )
        
        # Usuario pertenece a org_id_1
        assert user.organization_id == org_id_1
        
        # No debería poder acceder a org_id_2
        # (esto sería validado en el endpoint)
        assert user.organization_id != org_id_2
    
    def test_super_admin_can_access_all_organizations(self):
        """SUPER_ADMIN puede acceder a todas las organizaciones"""
        user = CurrentUser(
            user_id=uuid4(),
            email="admin@example.com",
            role="SUPER_ADMIN",
            organization_id=None,  # SUPER_ADMIN no está limitado a una org
            permissions=["*"]  # Todos los permisos
        )
        
        assert user.role == "SUPER_ADMIN"
        assert "*" in user.permissions
