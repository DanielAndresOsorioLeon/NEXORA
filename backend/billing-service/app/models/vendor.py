"""
Modelos ORM - Vendor (Proveedores)
FASE 5 - Billing Service
"""

from sqlalchemy import Column, String, Boolean, DateTime, UUID, Text, ForeignKey, Index, Integer
from datetime import datetime
import uuid

from app.core.database import Base

class Vendor(Base):
    """Modelo para Proveedores"""
    __tablename__ = "vendors"
    __table_args__ = (
        {"schema": "billing"},
        Index("idx_organization_vendor", "organization_id", "is_active"),
    )

    # Identificadores
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID, ForeignKey("tenant.organizations.id"), nullable=False)

    # Información básica
    name = Column(String(255), nullable=False)
    business_id = Column(String(50), nullable=True)  # NIT, RUC, etc.
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)

    # Ubicación
    address = Column(String(500), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    postal_code = Column(String(20), nullable=True)

    # Contacto
    contact_person = Column(String(255), nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(20), nullable=True)

    # Términos comerciales
    payment_terms = Column(String(100), nullable=True)

    # Estado
    is_active = Column(Boolean, default=True)

    # Información bancaria
    bank_account_number = Column(String(50), nullable=True)
    bank_name = Column(String(255), nullable=True)

    # Notas
    notes = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    version = Column(Integer, default=1)

    def __repr__(self):
        return f"<Vendor(id={self.id}, name={self.name}, is_active={self.is_active})>"

    def deactivate(self):
        """Desactivar proveedor"""
        self.is_active = False
        self.updated_at = datetime.utcnow()

    def activate(self):
        """Activar proveedor"""
        self.is_active = True
        self.updated_at = datetime.utcnow()

    def soft_delete(self):
        """Soft delete"""
        self.deleted_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.deactivate()
