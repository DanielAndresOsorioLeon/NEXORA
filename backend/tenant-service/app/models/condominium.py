"""
Modelo de Conjunto Residencial (Condominium)
"""
from uuid import uuid4
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Enum as SQLEnum, Float, Index
from sqlalchemy.dialects.postgresql import UUID
import enum

from app.db.database import Base


class CondominiumType(str, enum.Enum):
    """Tipos de conjunto residencial"""
    APARTMENT = "APARTMENT"
    HOUSE = "HOUSE"
    MIXED = "MIXED"


class Condominium(Base):
    """Modelo de Conjunto Residencial"""
    
    __tablename__ = "condominiums"
    __table_args__ = (
        Index("ix_condo_org_id", "organization_id"),
        Index("ix_condo_slug", "slug"),
        Index("ix_condo_type", "condominium_type"),
        Index("ix_condo_active", "is_active"),
        Index("ix_condo_created_at", "created_at"),
        {"schema": "tenant"},
    )
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    organization_id = Column(
        UUID(as_uuid=True),
        ForeignKey("tenant.organizations.id", ondelete="CASCADE"),
        nullable=False
    )
    name = Column(String(255), nullable=False)
    slug = Column(String(100), nullable=False)
    description = Column(String(500))
    condominium_type = Column(
        SQLEnum(CondominiumType),
        default=CondominiumType.APARTMENT,
        nullable=False
    )
    address = Column(String(255))
    city = Column(String(100))
    state = Column(String(50))
    zip_code = Column(String(20))
    country = Column(String(100), default="Colombia")
    
    # Información de administración
    admin_name = Column(String(255))
    admin_email = Column(String(100))
    admin_phone = Column(String(20))
    
    # Características
    total_units = Column(Float, default=0)  # Cantidad de unidades
    total_parkings = Column(Float, default=0)  # Total de parqueaderos
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Condominium {self.name}>"
