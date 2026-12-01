"""
Modelo de Organización
"""
from uuid import uuid4
from datetime import datetime
from sqlalchemy import Column, String, Enum as SQLEnum, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
import enum

from app.db.database import Base


class OrganizationType(str, enum.Enum):
    """Tipos de organización"""
    COMPANY = "COMPANY"
    INDEPENDENT = "INDEPENDENT"


class Organization(Base):
    """Modelo de Organización en BD"""
    
    __tablename__ = "organizations"
    __table_args__ = ({"schema": "tenant"},)
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    name = Column(String(255), nullable=False)
    slug = Column(String(100), nullable=False, unique=True)
    description = Column(String(500))
    organization_type = Column(
        SQLEnum(OrganizationType),
        default=OrganizationType.COMPANY,
        nullable=False
    )
    nit = Column(String(20))  # Número de Identificación Tributaria
    contact_email = Column(String(100))
    contact_phone = Column(String(20))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Organization {self.name}>"
