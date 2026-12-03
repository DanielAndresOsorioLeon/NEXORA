"""
Sistema de soft delete y audit logs

Proporciona:
1. Soft Delete: marcar registros como deleted en lugar de eliminarlos
2. Audit Log: registrar quién, cuándo y qué cambios se hicieron
"""

from datetime import datetime
from typing import Optional
from uuid import UUID
import logging

from sqlalchemy import Column, DateTime, String, Text, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import declarative_mixin, Session
from pydantic import BaseModel

logger = logging.getLogger(__name__)


@declarative_mixin
class SoftDeleteMixin:
    """
    Mixin para agregar soft delete a un modelo SQLAlchemy
    
    Uso:
        class Organization(Base, SoftDeleteMixin):
            __tablename__ = "organizations"
            id = Column(UUID, primary_key=True)
            name = Column(String)
            # ... otros campos ...
        
        # Al "eliminar":
        org = db.query(Organization).get(org_id)
        org.delete()  # Marca como deleted, no elimina el registro
        db.commit()
        
        # Al consultar (automático):
        orgs = db.query(Organization).filter_by(deleted_at=None).all()  # Solo activos
    """
    
    deleted_at: Optional[datetime] = Column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
        index=True,
        comment="Marca de soft delete. NULL = registro activo"
    )
    
    def delete(self):
        """Marcar como eliminado (soft delete)"""
        self.deleted_at = datetime.utcnow()
    
    def restore(self):
        """Restaurar un registro eliminado"""
        self.deleted_at = None
    
    @property
    def is_deleted(self) -> bool:
        """Verificar si el registro está eliminado"""
        return self.deleted_at is not None


class AuditLog(BaseModel):
    """
    Esquema para registrar cambios en los datos
    
    Registra:
    - Qué modelo fue modificado
    - Qué acción (create, update, delete)
    - Quién lo hizo (user_id)
    - Cuándo
    - Qué cambió (previous_values vs new_values)
    """
    
    id: Optional[UUID] = None
    entity_type: str  # "Organization", "Condominium", etc
    entity_id: UUID
    action: str  # "CREATE", "UPDATE", "DELETE", "RESTORE"
    user_id: UUID
    timestamp: Optional[datetime] = None
    previous_values: Optional[dict] = None  # JSON con valores anteriores
    new_values: Optional[dict] = None  # JSON con nuevos valores
    description: Optional[str] = None  # Descripción human-readable


class AuditLogger:
    """
    Gestor de audit logs
    
    Uso:
        audit = AuditLogger(db_session)
        
        # Registrar creación
        audit.log_create(
            entity_type="Organization",
            entity_id=org.id,
            user_id=current_user.user_id,
            new_values={"name": "Mi Organización", "type": "COMPANY"}
        )
        
        # Registrar actualización
        audit.log_update(
            entity_type="Organization",
            entity_id=org.id,
            user_id=current_user.user_id,
            previous_values={"name": "Viejo Nombre"},
            new_values={"name": "Nuevo Nombre"}
        )
        
        # Registrar eliminación
        audit.log_delete(
            entity_type="Organization",
            entity_id=org.id,
            user_id=current_user.user_id
        )
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def log_create(
        self,
        entity_type: str,
        entity_id: UUID,
        user_id: UUID,
        new_values: dict,
        description: Optional[str] = None
    ):
        """Registrar creación de entidad"""
        # TODO: Implementar cuando tengamos modelo AuditLog en BD
        logger.info(
            f"📝 CREATE {entity_type}:{entity_id} by {user_id}: {new_values}"
        )
    
    def log_update(
        self,
        entity_type: str,
        entity_id: UUID,
        user_id: UUID,
        previous_values: dict,
        new_values: dict,
        description: Optional[str] = None
    ):
        """Registrar actualización de entidad"""
        # Mostrar solo cambios realizados
        changes = {}
        for key in new_values:
            if previous_values.get(key) != new_values.get(key):
                changes[key] = {
                    "from": previous_values.get(key),
                    "to": new_values.get(key)
                }
        
        logger.info(
            f"✏️ UPDATE {entity_type}:{entity_id} by {user_id}: {changes}"
        )
    
    def log_delete(
        self,
        entity_type: str,
        entity_id: UUID,
        user_id: UUID,
        description: Optional[str] = None
    ):
        """Registrar eliminación de entidad (soft delete)"""
        logger.info(
            f"🗑️ DELETE {entity_type}:{entity_id} by {user_id}"
        )
    
    def log_restore(
        self,
        entity_type: str,
        entity_id: UUID,
        user_id: UUID
    ):
        """Registrar restauración de entidad eliminada"""
        logger.info(
            f"♻️ RESTORE {entity_type}:{entity_id} by {user_id}"
        )


def compare_dicts(old: dict, new: dict) -> dict:
    """
    Comparar dos diccionarios y retornar solo los cambios
    
    Args:
        old: Valores anteriores
        new: Nuevos valores
    
    Retorna:
        Dict con cambios: {"field": {"from": old_value, "to": new_value}}
    
    Uso:
        changes = compare_dicts(
            {"name": "Viejo", "active": True},
            {"name": "Nuevo", "active": True}
        )
        # Retorna: {"name": {"from": "Viejo", "to": "Nuevo"}}
    """
    changes = {}
    
    all_keys = set(old.keys()) | set(new.keys())
    
    for key in all_keys:
        old_val = old.get(key)
        new_val = new.get(key)
        
        if old_val != new_val:
            changes[key] = {
                "from": old_val,
                "to": new_val
            }
    
    return changes


# Tipos de auditoría a registrar
AUDIT_EVENTS = {
    "CREATE": "Crear",
    "UPDATE": "Actualizar",
    "DELETE": "Eliminar (soft)",
    "RESTORE": "Restaurar",
    "ACTIVATE": "Activar",
    "DEACTIVATE": "Desactivar",
    "ASSIGN_ROLE": "Asignar rol",
    "REVOKE_ROLE": "Revocar rol",
    "GRANT_PERMISSION": "Otorgar permiso",
    "REVOKE_PERMISSION": "Revocar permiso",
}
