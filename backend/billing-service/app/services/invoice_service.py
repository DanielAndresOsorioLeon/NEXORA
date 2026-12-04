"""
Invoice Service - Lógica de negocio para facturas
FASE 5.4 - Billing Service
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional, Tuple
from uuid import UUID
import logging

from app.models import Invoice, AuditLog, InvoiceStatus
from app.schemas import (
    CreateInvoiceRequest,
    UpdateInvoiceRequest,
    MarkInvoicePaidRequest,
    SendInvoiceRequest,
    InvoiceResponse,
    InvoiceListResponse,
    InvoiceSummaryResponse,
)
from app.core.exceptions import (
    ResourceNotFound,
    InvalidAmount,
    InvalidStatus,
    MultiTenantViolation,
)

logger = logging.getLogger(__name__)

class InvoiceService:
    """Servicio para gestionar facturas"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_invoice(
        self,
        request: CreateInvoiceRequest,
        organization_id: UUID
    ) -> InvoiceResponse:
        """Crear nueva factura"""
        # Validar multi-tenant
        if request.organization_id != organization_id:
            raise MultiTenantViolation()
        
        # Validar monto
        if request.total_amount <= 0:
            raise InvalidAmount()
        
        # Generar número de factura único
        invoice_number = self._generate_invoice_number(organization_id)
        
        # Crear factura
        invoice = Invoice(
            organization_id=request.organization_id,
            condominium_id=request.condominium_id,
            member_id=request.member_id,
            invoice_number=invoice_number,
            description=request.description,
            subtotal=request.subtotal,
            tax_amount=request.tax_amount,
            total_amount=request.total_amount,
            currency=request.currency,
            invoice_date=request.invoice_date,
            due_date=request.due_date,
            status=InvoiceStatus.DRAFT.value,
            notes=request.notes,
            created_by=request.created_by,
        )
        
        self.db.add(invoice)
        self.db.commit()
        self.db.refresh(invoice)
        
        logger.info(f"Invoice created: {invoice.id} ({invoice_number})")
        self._create_audit_log(
            organization_id,
            "INVOICE",
            invoice.id,
            "CREATE",
            request.created_by,
            new_values=self._model_to_dict(invoice)
        )
        
        return InvoiceResponse.from_orm(invoice)
    
    def get_invoice(
        self,
        invoice_id: UUID,
        organization_id: UUID
    ) -> InvoiceResponse:
        """Obtener factura por ID"""
        invoice = self.db.query(Invoice).filter(
            and_(
                Invoice.id == invoice_id,
                Invoice.organization_id == organization_id,
                Invoice.deleted_at.is_(None)
            )
        ).first()
        
        if not invoice:
            raise ResourceNotFound("Invoice")
        
        return InvoiceResponse.from_orm(invoice)
    
    def get_invoice_by_number(
        self,
        invoice_number: str,
        organization_id: UUID
    ) -> InvoiceResponse:
        """Obtener factura por número"""
        invoice = self.db.query(Invoice).filter(
            and_(
                Invoice.invoice_number == invoice_number,
                Invoice.organization_id == organization_id,
                Invoice.deleted_at.is_(None)
            )
        ).first()
        
        if not invoice:
            raise ResourceNotFound("Invoice")
        
        return InvoiceResponse.from_orm(invoice)
    
    def list_invoices(
        self,
        organization_id: UUID,
        skip: int = 0,
        limit: int = 10,
        status: Optional[str] = None,
        member_id: Optional[UUID] = None,
        condominium_id: Optional[UUID] = None,
    ) -> Tuple[List[InvoiceListResponse], int]:
        """Listar facturas con filtros"""
        query = self.db.query(Invoice).filter(
            and_(
                Invoice.organization_id == organization_id,
                Invoice.deleted_at.is_(None)
            )
        )
        
        if status:
            query = query.filter(Invoice.status == status)
        
        if member_id:
            query = query.filter(Invoice.member_id == member_id)
        
        if condominium_id:
            query = query.filter(Invoice.condominium_id == condominium_id)
        
        total = query.count()
        
        invoices = query.order_by(
            desc(Invoice.created_at)
        ).offset(skip).limit(limit).all()
        
        return [InvoiceListResponse.from_orm(i) for i in invoices], total
    
    def update_invoice(
        self,
        invoice_id: UUID,
        request: UpdateInvoiceRequest,
        organization_id: UUID,
        user_id: UUID
    ) -> InvoiceResponse:
        """Actualizar factura"""
        invoice = self.db.query(Invoice).filter(
            and_(
                Invoice.id == invoice_id,
                Invoice.organization_id == organization_id,
                Invoice.deleted_at.is_(None)
            )
        ).first()
        
        if not invoice:
            raise ResourceNotFound("Invoice")
        
        # No permitir actualizar si ya está enviada o pagada
        if invoice.status in [InvoiceStatus.SENT.value, InvoiceStatus.PAID.value]:
            raise InvalidStatus("Cannot update sent or paid invoice")
        
        old_values = self._model_to_dict(invoice)
        
        # Actualizar campos
        if request.description:
            invoice.description = request.description
        if request.subtotal:
            if request.subtotal < 0:
                raise InvalidAmount()
            invoice.subtotal = request.subtotal
        if request.tax_amount:
            if request.tax_amount < 0:
                raise InvalidAmount()
            invoice.tax_amount = request.tax_amount
        if request.total_amount:
            if request.total_amount <= 0:
                raise InvalidAmount()
            invoice.total_amount = request.total_amount
        if request.due_date:
            invoice.due_date = request.due_date
        if request.notes:
            invoice.notes = request.notes
        
        invoice.updated_at = datetime.utcnow()
        invoice.version += 1
        
        self.db.commit()
        self.db.refresh(invoice)
        
        logger.info(f"Invoice updated: {invoice.id}")
        self._create_audit_log(
            organization_id,
            "INVOICE",
            invoice.id,
            "UPDATE",
            user_id,
            old_values=old_values,
            new_values=self._model_to_dict(invoice)
        )
        
        return InvoiceResponse.from_orm(invoice)
    
    def send_invoice(
        self,
        invoice_id: UUID,
        request: SendInvoiceRequest,
        organization_id: UUID,
        sent_by: UUID
    ) -> InvoiceResponse:
        """Enviar factura"""
        invoice = self.db.query(Invoice).filter(
            and_(
                Invoice.id == invoice_id,
                Invoice.organization_id == organization_id,
                Invoice.deleted_at.is_(None)
            )
        ).first()
        
        if not invoice:
            raise ResourceNotFound("Invoice")
        
        old_status = invoice.status
        invoice.send(request.email_address, sent_by)
        
        self.db.commit()
        self.db.refresh(invoice)
        
        # TODO: Implementar envío real de email
        logger.info(f"Invoice sent: {invoice.id} to {request.email_address}")
        
        self._create_audit_log(
            organization_id,
            "INVOICE",
            invoice.id,
            "SEND",
            sent_by,
            old_values={"status": old_status},
            new_values={"status": invoice.status, "sent_to": request.email_address}
        )
        
        return InvoiceResponse.from_orm(invoice)
    
    def mark_invoice_as_paid(
        self,
        invoice_id: UUID,
        request: MarkInvoicePaidRequest,
        organization_id: UUID,
        processed_by: UUID
    ) -> InvoiceResponse:
        """Marcar factura como pagada"""
        invoice = self.db.query(Invoice).filter(
            and_(
                Invoice.id == invoice_id,
                Invoice.organization_id == organization_id,
                Invoice.deleted_at.is_(None)
            )
        ).first()
        
        if not invoice:
            raise ResourceNotFound("Invoice")
        
        old_status = invoice.status
        invoice.mark_as_paid(
            received_date=request.received_date or datetime.utcnow(),
            confirmation_number=request.confirmation_number
        )
        
        self.db.commit()
        self.db.refresh(invoice)
        
        logger.info(f"Invoice marked as paid: {invoice.id}")
        self._create_audit_log(
            organization_id,
            "INVOICE",
            invoice.id,
            "MARK_PAID",
            processed_by,
            old_values={"status": old_status},
            new_values={"status": invoice.status}
        )
        
        return InvoiceResponse.from_orm(invoice)
    
    def void_invoice(
        self,
        invoice_id: UUID,
        organization_id: UUID,
        voided_by: UUID,
        reason: Optional[str] = None
    ) -> InvoiceResponse:
        """Anular factura"""
        invoice = self.db.query(Invoice).filter(
            and_(
                Invoice.id == invoice_id,
                Invoice.organization_id == organization_id,
                Invoice.deleted_at.is_(None)
            )
        ).first()
        
        if not invoice:
            raise ResourceNotFound("Invoice")
        
        old_status = invoice.status
        invoice.void()
        if reason:
            invoice.notes = f"Voided: {reason}"
        
        self.db.commit()
        self.db.refresh(invoice)
        
        logger.info(f"Invoice voided: {invoice.id}")
        self._create_audit_log(
            organization_id,
            "INVOICE",
            invoice.id,
            "VOID",
            voided_by,
            old_values={"status": old_status},
            new_values={"status": invoice.status, "reason": reason}
        )
        
        return InvoiceResponse.from_orm(invoice)
    
    def delete_invoice(
        self,
        invoice_id: UUID,
        organization_id: UUID,
        deleted_by: UUID
    ) -> None:
        """Eliminar factura (soft delete)"""
        invoice = self.db.query(Invoice).filter(
            and_(
                Invoice.id == invoice_id,
                Invoice.organization_id == organization_id,
                Invoice.deleted_at.is_(None)
            )
        ).first()
        
        if not invoice:
            raise ResourceNotFound("Invoice")
        
        old_values = self._model_to_dict(invoice)
        invoice.soft_delete()
        
        self.db.commit()
        
        logger.info(f"Invoice deleted: {invoice.id}")
        self._create_audit_log(
            organization_id,
            "INVOICE",
            invoice.id,
            "DELETE",
            deleted_by,
            old_values=old_values,
            new_values={"deleted_at": str(invoice.deleted_at)}
        )
    
    def get_invoice_summary(
        self,
        organization_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        member_id: Optional[UUID] = None
    ) -> InvoiceSummaryResponse:
        """Obtener resumen de facturas"""
        query = self.db.query(Invoice).filter(
            and_(
                Invoice.organization_id == organization_id,
                Invoice.deleted_at.is_(None)
            )
        )
        
        if start_date:
            query = query.filter(Invoice.invoice_date >= start_date)
        if end_date:
            query = query.filter(Invoice.invoice_date <= end_date)
        if member_id:
            query = query.filter(Invoice.member_id == member_id)
        
        invoices = query.all()
        
        by_status = {}
        total_by_month = {}
        
        for invoice in invoices:
            # By status
            status = invoice.status
            if status not in by_status:
                by_status[status] = {"count": 0, "amount": Decimal(0)}
            by_status[status]["count"] += 1
            by_status[status]["amount"] += invoice.total_amount
            
            # By month
            month_key = invoice.invoice_date.strftime("%Y-%m")
            if month_key not in total_by_month:
                total_by_month[month_key] = Decimal(0)
            total_by_month[month_key] += invoice.total_amount
        
        total_amount = sum(i.total_amount for i in invoices)
        draft_amount = sum(
            i.total_amount for i in invoices if i.status == InvoiceStatus.DRAFT.value
        )
        sent_amount = sum(
            i.total_amount for i in invoices if i.status == InvoiceStatus.SENT.value
        )
        paid_amount = sum(
            i.total_amount for i in invoices if i.status == InvoiceStatus.PAID.value
        )
        voided_amount = sum(
            i.total_amount for i in invoices if i.status == InvoiceStatus.VOIDED.value
        )
        
        return InvoiceSummaryResponse(
            total_invoices=len(invoices),
            total_amount=total_amount,
            draft_amount=draft_amount,
            sent_amount=sent_amount,
            paid_amount=paid_amount,
            voided_amount=voided_amount,
            by_status=by_status,
            by_month=total_by_month
        )
    
    def _generate_invoice_number(self, organization_id: UUID) -> str:
        """Generar número único de factura"""
        # Formato: ORG-YYYY-XXXXXX (ej: ORG-2024-000001)
        from datetime import datetime
        
        # Obtener último invoice del año
        year = datetime.utcnow().year
        last_invoice = self.db.query(Invoice).filter(
            and_(
                Invoice.organization_id == organization_id,
                Invoice.invoice_number.startswith(f"{year}")
            )
        ).order_by(desc(Invoice.created_at)).first()
        
        if last_invoice:
            # Extraer número y sumar 1
            last_number = int(last_invoice.invoice_number.split("-")[-1])
            new_number = last_number + 1
        else:
            new_number = 1
        
        return f"INV-{year}-{new_number:06d}"
    
    def _model_to_dict(self, invoice: Invoice) -> dict:
        """Convertir modelo a diccionario"""
        return {
            "id": str(invoice.id),
            "invoice_number": invoice.invoice_number,
            "total_amount": float(invoice.total_amount),
            "status": invoice.status,
            "invoice_date": str(invoice.invoice_date),
            "created_at": str(invoice.created_at),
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
