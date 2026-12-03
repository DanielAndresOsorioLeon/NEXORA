"""
Modelos de Roles y Permisos
"""
from uuid import uuid4
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Enum as SQLEnum, Table, Index
from sqlalchemy.dialects.postgresql import UUID
import enum

from app.db.database import Base


class RoleScope(str, enum.Enum):
    """Alcance de los roles"""
    PLATFORM = "PLATFORM"  # Todo el sistema
    ORGANIZATION = "ORGANIZATION"  # A nivel de organización
    CONDOMINIUM = "CONDOMINIUM"  # A nivel de conjunto


class Role(Base):
    """Modelo de Rol"""
    
    __tablename__ = "roles"
    __table_args__ = (
        Index("ix_role_code", "code"),
        Index("ix_role_scope", "scope"),
        Index("ix_role_active", "is_active"),
        {"schema": "tenant"},
    )
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    code = Column(String(50), nullable=False, unique=True)  # SUPER_ADMIN, COMPANY_ADMIN, etc
    name = Column(String(255), nullable=False)  # Nombre legible
    description = Column(String(500))
    scope = Column(
        SQLEnum(RoleScope),
        default=RoleScope.ORGANIZATION,
        nullable=False
    )
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Role {self.code}>"


class Permission(Base):
    """Modelo de Permiso"""
    
    __tablename__ = "permissions"
    __table_args__ = (
        Index("ix_permission_code", "code"),
        {"schema": "tenant"},
    )
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    code = Column(String(100), nullable=False, unique=True)  # organization.create, etc
    description = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Permission {self.code}>"


class RolePermission(Base):
    """Relación entre Roles y Permisos"""
    
    __tablename__ = "role_permissions"
    __table_args__ = (
        Index("ix_role_perm_role_id", "role_id"),
        Index("ix_role_perm_perm_id", "permission_id"),
        {"schema": "tenant"},
    )
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    role_id = Column(
        UUID(as_uuid=True),
        ForeignKey("tenant.roles.id", ondelete="CASCADE"),
        nullable=False
    )
    permission_id = Column(
        UUID(as_uuid=True),
        ForeignKey("tenant.permissions.id", ondelete="CASCADE"),
        nullable=False
    )
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<RolePermission role={self.role_id} permission={self.permission_id}>"
