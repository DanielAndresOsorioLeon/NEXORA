"""
Vendor Service - Lógica de negocio para proveedores
FASE 5.4 - Billing Service
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from datetime import datetime
from typing import List, Optional, Tuple
from uuid import UUID
import logging

from app.models import Vendor, AuditLog
from app.schemas import (
    CreateVendorRequest,
    UpdateVendorRequest,
    VendorResponse,
    VendorListResponse,
    VendorSummaryResponse,
)
from app.core.exceptions import (
    ResourceNotFound,
    MultiTenantViolation,
)

logger = logging.getLogger(__name__)

class VendorService:
    """Servicio para gestionar proveedores"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_vendor(
        self,
        request: CreateVendorRequest,
        organization_id: UUID
    ) -> VendorResponse:
        """Crear nuevo proveedor"""
        # Validar multi-tenant
        if request.organization_id != organization_id:
            raise MultiTenantViolation()
        
        # Verificar que no exista vendor con mismo email o RFC
        existing = self.db.query(Vendor).filter(
            and_(
                Vendor.organization_id == organization_id,
                (Vendor.email == request.email) | (Vendor.rfc == request.rfc),
                Vendor.deleted_at.is_(None)
            )
        ).first()
        
        if existing:
            raise ValueError("Vendor with this email or RFC already exists")
        
        # Crear proveedor
        vendor = Vendor(
            organization_id=request.organization_id,
            name=request.name,
            contact_person=request.contact_person,
            email=request.email,
            phone=request.phone,
            address=request.address,
            city=request.city,
            state=request.state,
            postal_code=request.postal_code,
            country=request.country,
            rfc=request.rfc,
            bank_account=request.bank_account,
            bank_name=request.bank_name,
            payment_terms=request.payment_terms,
            tax_id=request.tax_id,
            notes=request.notes,
            is_active=True,
            created_by=request.created_by,
        )
        
        self.db.add(vendor)
        self.db.commit()
        self.db.refresh(vendor)
        
        logger.info(f"Vendor created: {vendor.id} ({vendor.name})")
        self._create_audit_log(
            organization_id,
            "VENDOR",
            vendor.id,
            "CREATE",
            request.created_by,
            new_values=self._model_to_dict(vendor)
        )
        
        return VendorResponse.from_orm(vendor)
    
    def get_vendor(
        self,
        vendor_id: UUID,
        organization_id: UUID
    ) -> VendorResponse:
        """Obtener proveedor por ID"""
        vendor = self.db.query(Vendor).filter(
            and_(
                Vendor.id == vendor_id,
                Vendor.organization_id == organization_id,
                Vendor.deleted_at.is_(None)
            )
        ).first()
        
        if not vendor:
            raise ResourceNotFound("Vendor")
        
        return VendorResponse.from_orm(vendor)
    
    def get_vendor_by_rfc(
        self,
        rfc: str,
        organization_id: UUID
    ) -> VendorResponse:
        """Obtener proveedor por RFC"""
        vendor = self.db.query(Vendor).filter(
            and_(
                Vendor.rfc == rfc,
                Vendor.organization_id == organization_id,
                Vendor.deleted_at.is_(None)
            )
        ).first()
        
        if not vendor:
            raise ResourceNotFound("Vendor")
        
        return VendorResponse.from_orm(vendor)
    
    def list_vendors(
        self,
        organization_id: UUID,
        skip: int = 0,
        limit: int = 10,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> Tuple[List[VendorListResponse], int]:
        """Listar proveedores con filtros"""
        query = self.db.query(Vendor).filter(
            and_(
                Vendor.organization_id == organization_id,
                Vendor.deleted_at.is_(None)
            )
        )
        
        if is_active is not None:
            query = query.filter(Vendor.is_active == is_active)
        
        if search:
            # Buscar por nombre, email o RFC
            search_term = f"%{search}%"
            query = query.filter(
                (Vendor.name.ilike(search_term)) |
                (Vendor.email.ilike(search_term)) |
                (Vendor.rfc.ilike(search_term))
            )
        
        total = query.count()
        
        vendors = query.order_by(
            Vendor.name
        ).offset(skip).limit(limit).all()
        
        return [VendorListResponse.from_orm(v) for v in vendors], total
    
    def update_vendor(
        self,
        vendor_id: UUID,
        request: UpdateVendorRequest,
        organization_id: UUID,
        user_id: UUID
    ) -> VendorResponse:
        """Actualizar proveedor"""
        vendor = self.db.query(Vendor).filter(
            and_(
                Vendor.id == vendor_id,
                Vendor.organization_id == organization_id,
                Vendor.deleted_at.is_(None)
            )
        ).first()
        
        if not vendor:
            raise ResourceNotFound("Vendor")
        
        old_values = self._model_to_dict(vendor)
        
        # Actualizar campos
        if request.name:
            vendor.name = request.name
        if request.contact_person:
            vendor.contact_person = request.contact_person
        if request.email:
            vendor.email = request.email
        if request.phone:
            vendor.phone = request.phone
        if request.address:
            vendor.address = request.address
        if request.city:
            vendor.city = request.city
        if request.state:
            vendor.state = request.state
        if request.postal_code:
            vendor.postal_code = request.postal_code
        if request.country:
            vendor.country = request.country
        if request.bank_account:
            vendor.bank_account = request.bank_account
        if request.bank_name:
            vendor.bank_name = request.bank_name
        if request.payment_terms:
            vendor.payment_terms = request.payment_terms
        if request.notes:
            vendor.notes = request.notes
        if request.is_active is not None:
            vendor.is_active = request.is_active
        
        vendor.updated_at = datetime.utcnow()
        vendor.version += 1
        
        self.db.commit()
        self.db.refresh(vendor)
        
        logger.info(f"Vendor updated: {vendor.id}")
        self._create_audit_log(
            organization_id,
            "VENDOR",
            vendor.id,
            "UPDATE",
            user_id,
            old_values=old_values,
            new_values=self._model_to_dict(vendor)
        )
        
        return VendorResponse.from_orm(vendor)
    
    def activate_vendor(
        self,
        vendor_id: UUID,
        organization_id: UUID,
        user_id: UUID
    ) -> VendorResponse:
        """Activar proveedor"""
        vendor = self.db.query(Vendor).filter(
            and_(
                Vendor.id == vendor_id,
                Vendor.organization_id == organization_id,
                Vendor.deleted_at.is_(None)
            )
        ).first()
        
        if not vendor:
            raise ResourceNotFound("Vendor")
        
        old_status = vendor.is_active
        vendor.is_active = True
        vendor.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(vendor)
        
        logger.info(f"Vendor activated: {vendor.id}")
        self._create_audit_log(
            organization_id,
            "VENDOR",
            vendor.id,
            "ACTIVATE",
            user_id,
            old_values={"is_active": old_status},
            new_values={"is_active": vendor.is_active}
        )
        
        return VendorResponse.from_orm(vendor)
    
    def deactivate_vendor(
        self,
        vendor_id: UUID,
        organization_id: UUID,
        user_id: UUID
    ) -> VendorResponse:
        """Desactivar proveedor"""
        vendor = self.db.query(Vendor).filter(
            and_(
                Vendor.id == vendor_id,
                Vendor.organization_id == organization_id,
                Vendor.deleted_at.is_(None)
            )
        ).first()
        
        if not vendor:
            raise ResourceNotFound("Vendor")
        
        old_status = vendor.is_active
        vendor.is_active = False
        vendor.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(vendor)
        
        logger.info(f"Vendor deactivated: {vendor.id}")
        self._create_audit_log(
            organization_id,
            "VENDOR",
            vendor.id,
            "DEACTIVATE",
            user_id,
            old_values={"is_active": old_status},
            new_values={"is_active": vendor.is_active}
        )
        
        return VendorResponse.from_orm(vendor)
    
    def delete_vendor(
        self,
        vendor_id: UUID,
        organization_id: UUID,
        deleted_by: UUID
    ) -> None:
        """Eliminar proveedor (soft delete)"""
        vendor = self.db.query(Vendor).filter(
            and_(
                Vendor.id == vendor_id,
                Vendor.organization_id == organization_id,
                Vendor.deleted_at.is_(None)
            )
        ).first()
        
        if not vendor:
            raise ResourceNotFound("Vendor")
        
        old_values = self._model_to_dict(vendor)
        vendor.soft_delete()
        
        self.db.commit()
        
        logger.info(f"Vendor deleted: {vendor.id}")
        self._create_audit_log(
            organization_id,
            "VENDOR",
            vendor.id,
            "DELETE",
            deleted_by,
            old_values=old_values,
            new_values={"deleted_at": str(vendor.deleted_at)}
        )
    
    def get_vendor_summary(
        self,
        organization_id: UUID
    ) -> VendorSummaryResponse:
        """Obtener resumen de proveedores"""
        query = self.db.query(Vendor).filter(
            and_(
                Vendor.organization_id == organization_id,
                Vendor.deleted_at.is_(None)
            )
        )
        
        total_vendors = query.count()
        active_vendors = query.filter(Vendor.is_active == True).count()
        inactive_vendors = query.filter(Vendor.is_active == False).count()
        
        return VendorSummaryResponse(
            total_vendors=total_vendors,
            active_vendors=active_vendors,
            inactive_vendors=inactive_vendors
        )
    
    def _model_to_dict(self, vendor: Vendor) -> dict:
        """Convertir modelo a diccionario"""
        return {
            "id": str(vendor.id),
            "name": vendor.name,
            "email": vendor.email,
            "rfc": vendor.rfc,
            "is_active": vendor.is_active,
            "created_at": str(vendor.created_at),
        }
    
    def _create_audit_log(
        self,
        organization_id: UUID,
        entity_type: str,
        entity_id: UUID,
        action: str,
        user_id: UUID,
        old_values: Optional[dict] = None,
        new_values: Optional[dict] = None,
        ip_address: Optional[str] = None
    ) -> None:
        """Crear log de auditoría"""
        audit_log = AuditLog.create_log(
            organization_id=organization_id,
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            user_id=user_id,
            old_values=old_values,
            new_values=new_values,
            ip_address=ip_address
        )
        
        self.db.add(audit_log)
        self.db.commit()
