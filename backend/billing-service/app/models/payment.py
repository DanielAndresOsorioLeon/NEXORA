"""
Modelos ORM - Payment (Pagos de Administración)
FASE 5 - Billing Service
"""

from sqlalchemy import Column, String, Numeric, Date, DateTime, UUID, Text, ForeignKey, Index, Integer
from datetime import datetime
import uuid

from app.core.database import Base

class Payment(Base):
    """Modelo para Pagos de Administración"""
    __tablename__ = "payments"
    __table_args__ = (
        {"schema": "billing"},
        Index("idx_organization_period", "organization_id", "period_month"),
        Index("idx_membership_period", "membership_id", "period_month"),
        Index("idx_status", "status"),
    )

    # Identificadores
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID, ForeignKey("tenant.organizations.id"), nullable=False)
    condominium_id = Column(UUID, ForeignKey("tenant.condominiums.id"), nullable=False)
    membership_id = Column(UUID, ForeignKey("tenant.memberships.id"), nullable=False)
    invoice_id = Column(UUID, ForeignKey("billing.invoices.id"), nullable=True)

    # Período
    period_month = Column(String(7), nullable=False)  # YYYY-MM

    # Montos
    base_amount = Column(Numeric(10, 2), nullable=False)
    additional_charges = Column(Numeric(10, 2), default=0)
    discounts = Column(Numeric(10, 2), default=0)
    total_amount = Column(Numeric(10, 2), nullable=False)
    
    currency = Column(String(3), default="COP")

    # Fechas
    payment_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False)
    actual_payment_date = Column(Date, nullable=True)

    # Estado
    status = Column(String(20), default="PENDING", nullable=False)
    payment_method = Column(String(50), nullable=True)
    reference_number = Column(String(100), nullable=True)

    # Adicionales
    late_fees = Column(Numeric(10, 2), default=0)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    version = Column(Integer, default=1)

    def __repr__(self):
        return f"<Payment(id={self.id}, period={self.period_month}, total={self.total_amount})>"

    def mark_as_paid(self, payment_method: str, reference: str = None, paid_date: Date = None):
        """Marcar como pagado"""
        self.status = "PAID"
        self.payment_method = payment_method
        self.reference_number = reference
        self.actual_payment_date = paid_date or datetime.utcnow().date()
        self.updated_at = datetime.utcnow()

    def calculate_late_fees(self, daily_rate: float):
        """Calcular moratorios"""
        from datetime import date
        if date.today() > self.due_date:
            days_late = (date.today() - self.due_date).days
            self.late_fees = Numeric(self.total_amount * daily_rate * days_late)
            self.updated_at = datetime.utcnow()

    def soft_delete(self):
        """Soft delete"""
        self.deleted_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
