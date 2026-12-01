"""
Modelos de Membresía (Relaciones Usuario-Organización y Usuario-Conjunto)
"""
from uuid import uuid4
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
import enum

from app.db.database import Base


class MembershipStatus(str, enum.Enum):
    """Estados de membresía"""
    PENDING = "PENDING"
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    INACTIVE = "INACTIVE"


class UserOrganization(Base):
    """Membresía de usuario en una organización"""
    
    __tablename__ = "user_organizations"
    __table_args__ = ({"schema": "tenant"},)
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    user_id = Column(UUID(as_uuid=True), nullable=False)  # De Identity Service
    organization_id = Column(
        UUID(as_uuid=True),
        ForeignKey("tenant.organizations.id", ondelete="CASCADE"),
        nullable=False
    )
    role_id = Column(
        UUID(as_uuid=True),
        ForeignKey("tenant.roles.id"),
        nullable=False
    )
    status = Column(
        SQLEnum(MembershipStatus),
        default=MembershipStatus.ACTIVE,
        nullable=False
    )
    joined_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<UserOrganization user_id={self.user_id} org_id={self.organization_id}>"


class UserCondominium(Base):
    """Membresía de usuario en un conjunto residencial"""
    
    __tablename__ = "user_condominiums"
    __table_args__ = ({"schema": "tenant"},)
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    user_id = Column(UUID(as_uuid=True), nullable=False)  # De Identity Service
    condominium_id = Column(
        UUID(as_uuid=True),
        ForeignKey("tenant.condominiums.id", ondelete="CASCADE"),
        nullable=False
    )
    role_id = Column(
        UUID(as_uuid=True),
        ForeignKey("tenant.roles.id"),
        nullable=False
    )
    status = Column(
        SQLEnum(MembershipStatus),
        default=MembershipStatus.ACTIVE,
        nullable=False
    )
    # Para residentes, número de unidad
    unit_number = Column(String(50))
    # Información de parkings
    parking_slots = Column(String(500))  # JSON o lista de parqueaderos asignados
    
    joined_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<UserCondominium user_id={self.user_id} condo_id={self.condominium_id}>"
