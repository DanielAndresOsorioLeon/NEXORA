"""
Modelos ORM - AuditLog (Auditoría)
FASE 5 - Billing Service
"""

from sqlalchemy import Column, String, UUID, DateTime, JSON, ForeignKey, Index
from datetime import datetime
import uuid

from app.core.database import Base

class AuditLog(Base):
    """Modelo para Logs de Auditoría Financiera"""
    __tablename__ = "audit_logs"
    __table_args__ = (
        {"schema": "billing"},
        Index("idx_organization_entity", "organization_id", "entity_type"),
        Index("idx_created_at", "created_at"),
    )

    # Identificadores
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID, ForeignKey("tenant.organizations.id"), nullable=False)

    # Entidad afectada
    entity_type = Column(String(50), nullable=False)  # EXPENSE, PAYMENT, INVOICE, VENDOR
    entity_id = Column(UUID, nullable=False)

    # Acción
    action = Column(String(50), nullable=False)  # CREATE, UPDATE, DELETE, APPROVE, REJECT, PAID

    # Cambios
    old_values = Column(JSON, nullable=True)
    new_values = Column(JSON, nullable=True)

    # Usuario
    user_id = Column(UUID, ForeignKey("identity.users.id"), nullable=False)
    ip_address = Column(String(50), nullable=True)

    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<AuditLog(id={self.id}, entity={self.entity_type}, action={self.action})>"

    @staticmethod
    def create_log(
        organization_id: UUID,
        entity_type: str,
        entity_id: UUID,
        action: str,
        user_id: UUID,
        old_values: dict = None,
        new_values: dict = None,
        ip_address: str = None
    ) -> "AuditLog":
        """Factory method para crear log de auditoría"""
        return AuditLog(
            organization_id=organization_id,
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            user_id=user_id,
            old_values=old_values,
            new_values=new_values,
            ip_address=ip_address
        )
