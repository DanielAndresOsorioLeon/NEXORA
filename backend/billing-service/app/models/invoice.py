"""
Modelos ORM - Invoice (Facturas)
FASE 5 - Billing Service
"""

from sqlalchemy import Column, String, Numeric, Date, DateTime, UUID, Text, ForeignKey, Index, Integer
from datetime import datetime
import uuid

from app.core.database import Base

class Invoice(Base):
    """Modelo para Facturas"""
    __tablename__ = "invoices"
    __table_args__ = (
        {"schema": "billing"},
        Index("idx_organization_number", "organization_id", "invoice_number"),
        Index("idx_membership", "membership_id"),
        Index("idx_status", "status"),
        Index("idx_due_date", "due_date"),
    )

    # Identificadores
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID, ForeignKey("tenant.organizations.id"), nullable=False)
    condominium_id = Column(UUID, ForeignKey("tenant.condominiums.id"), nullable=False)
    membership_id = Column(UUID, ForeignKey("tenant.memberships.id"), nullable=False)

    # Número de factura
    invoice_number = Column(String(50), unique=True, nullable=False)

    # Fechas
    issue_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False)
    paid_date = Column(Date, nullable=True)

    # Contenido
    concept = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    # Montos
    subtotal = Column(Numeric(10, 2), nullable=False)
    tax_amount = Column(Numeric(10, 2), default=0)
    discount_amount = Column(Numeric(10, 2), default=0)
    total_amount = Column(Numeric(10, 2), nullable=False)

    currency = Column(String(3), default="COP")

    # Estado
    status = Column(String(20), default="ISSUED", nullable=False)

    # Pago
    payment_reference = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)

    # Documento generado
    document_url = Column(String(500), nullable=True)

    # Auditoria
    created_by = Column(UUID, ForeignKey("identity.users.id"), nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    version = Column(Integer, default=1)

    def __repr__(self):
        return f"<Invoice(id={self.id}, number={self.invoice_number}, total={self.total_amount})>"

    def mark_as_sent(self):
        """Marcar como enviado"""
        self.status = "SENT"
        self.updated_at = datetime.utcnow()

    def mark_as_paid(self, reference: str = None, paid_date: Date = None):
        """Marcar como pagado"""
        self.status = "PAID"
        self.payment_reference = reference
        self.paid_date = paid_date or datetime.utcnow().date()
        self.updated_at = datetime.utcnow()

    def mark_as_overdue(self):
        """Marcar como vencida"""
        self.status = "OVERDUE"
        self.updated_at = datetime.utcnow()

    def cancel(self):
        """Cancelar factura"""
        self.status = "CANCELLED"
        self.updated_at = datetime.utcnow()

    def soft_delete(self):
        """Soft delete"""
        self.deleted_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
