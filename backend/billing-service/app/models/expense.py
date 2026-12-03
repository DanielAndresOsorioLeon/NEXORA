"""
Modelos ORM - Expense (Gastos)
FASE 5 - Billing Service
"""

from sqlalchemy import Column, String, Numeric, Date, DateTime, UUID, Text, ForeignKey, Index, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from enum import Enum as PyEnum

from app.core.database import Base

class ExpenseStatus(PyEnum):
    """Estados posibles de un gasto"""
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    PAID = "PAID"
    REJECTED = "REJECTED"

class ExpenseCategory(PyEnum):
    """Categorías de gastos"""
    UTILITIES = "UTILITIES"  # Servicios
    MAINTENANCE = "MAINTENANCE"  # Mantenimiento
    SECURITY = "SECURITY"  # Seguridad
    CLEANING = "CLEANING"  # Limpieza
    REPAIRS = "REPAIRS"  # Reparaciones
    ADMINISTRATION = "ADMINISTRATION"  # Administración
    OTHER = "OTHER"  # Otros

class Expense(Base):
    """Modelo para Gastos de Administración"""
    __tablename__ = "expenses"
    __table_args__ = (
        {"schema": "billing"},
        Index("idx_organization_condominium", "organization_id", "condominium_id"),
        Index("idx_expense_date", "expense_date"),
        Index("idx_status", "status"),
    )

    # Identificadores
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID, ForeignKey("tenant.organizations.id"), nullable=False)
    condominium_id = Column(UUID, ForeignKey("tenant.condominiums.id"), nullable=False)
    vendor_id = Column(UUID, ForeignKey("billing.vendors.id"), nullable=True)

    # Información del gasto
    category = Column(String(50), nullable=False)
    description = Column(String(255), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="COP")

    # Fechas
    expense_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=True)
    paid_date = Column(Date, nullable=True)

    # Estado
    status = Column(String(20), default="PENDING", nullable=False)
    payment_method = Column(String(50), nullable=True)

    # Documentación
    attachment_url = Column(String(500), nullable=True)
    notes = Column(Text, nullable=True)

    # Auditoria
    created_by = Column(UUID, ForeignKey("identity.users.id"), nullable=False)
    approved_by = Column(UUID, ForeignKey("identity.users.id"), nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    version = Column(type_=Integer, default=1)

    def __repr__(self):
        return f"<Expense(id={self.id}, description={self.description}, amount={self.amount})>"

    def mark_as_paid(self, payment_method: str, paid_date: Date = None):
        """Marcar como pagado"""
        self.status = ExpenseStatus.PAID.value
        self.payment_method = payment_method
        self.paid_date = paid_date or datetime.utcnow().date()
        self.updated_at = datetime.utcnow()

    def approve(self, approved_by: UUID):
        """Aprobar gasto"""
        self.status = ExpenseStatus.APPROVED.value
        self.approved_by = approved_by
        self.updated_at = datetime.utcnow()

    def reject(self):
        """Rechazar gasto"""
        self.status = ExpenseStatus.REJECTED.value
        self.updated_at = datetime.utcnow()

    def soft_delete(self):
        """Soft delete"""
        self.deleted_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
