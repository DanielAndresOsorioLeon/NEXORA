"""
Payment Service - Lógica de negocio para pagos
FASE 5.4 - Billing Service
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, desc, func
from datetime import datetime, date, timedelta
from decimal import Decimal
from typing import List, Optional, Tuple
from uuid import UUID
import logging

from app.models import Payment, AuditLog, PaymentStatus
from app.schemas import (
    CreatePaymentRequest,
    UpdatePaymentRequest,
    MarkPaymentPaidRequest,
    PaymentResponse,
    PaymentListResponse,
    PaymentSummaryResponse,
)
from app.core.exceptions import (
    ResourceNotFound,
    InvalidAmount,
    InvalidStatus,
    MultiTenantViolation,
)

logger = logging.getLogger(__name__)

class PaymentService:
    """Servicio para gestionar pagos"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_payment(
        self,
        request: CreatePaymentRequest,
        organization_id: UUID
    ) -> PaymentResponse:
        """Crear nuevo pago"""
        # Validar multi-tenant
        if request.organization_id != organization_id:
            raise MultiTenantViolation()
        
        # Validar monto
        if request.amount <= 0:
            raise InvalidAmount()
        
        # Crear pago
        payment = Payment(
            organization_id=request.organization_id,
            condominium_id=request.condominium_id,
            member_id=request.member_id,
            invoice_id=request.invoice_id,
            amount=request.amount,
            currency=request.currency,
            payment_date=request.payment_date,
            due_date=request.due_date,
            payment_method=request.payment_method.value,
            reference=request.reference,
            status=PaymentStatus.PENDING.value,
            notes=request.notes,
            created_by=request.created_by,
        )
        
        self.db.add(payment)
        self.db.commit()
        self.db.refresh(payment)
        
        logger.info(f"Payment created: {payment.id}")
        self._create_audit_log(
            organization_id,
            "PAYMENT",
            payment.id,
            "CREATE",
            request.created_by,
            new_values=self._model_to_dict(payment)
        )
        
        return PaymentResponse.from_orm(payment)
    
    def get_payment(
        self,
        payment_id: UUID,
        organization_id: UUID
    ) -> PaymentResponse:
        """Obtener pago por ID"""
        payment = self.db.query(Payment).filter(
            and_(
                Payment.id == payment_id,
                Payment.organization_id == organization_id,
                Payment.deleted_at.is_(None)
            )
        ).first()
        
        if not payment:
            raise ResourceNotFound("Payment")
        
        return PaymentResponse.from_orm(payment)
    
    def list_payments(
        self,
        organization_id: UUID,
        skip: int = 0,
        limit: int = 10,
        status: Optional[str] = None,
        member_id: Optional[UUID] = None,
        condominium_id: Optional[UUID] = None,
    ) -> Tuple[List[PaymentListResponse], int]:
        """Listar pagos con filtros"""
        query = self.db.query(Payment).filter(
            and_(
                Payment.organization_id == organization_id,
                Payment.deleted_at.is_(None)
            )
        )
        
        if status:
            query = query.filter(Payment.status == status)
        
        if member_id:
            query = query.filter(Payment.member_id == member_id)
        
        if condominium_id:
            query = query.filter(Payment.condominium_id == condominium_id)
        
        total = query.count()
        
        payments = query.order_by(
            desc(Payment.created_at)
        ).offset(skip).limit(limit).all()
        
        return [PaymentListResponse.from_orm(p) for p in payments], total
    
    def update_payment(
        self,
        payment_id: UUID,
        request: UpdatePaymentRequest,
        organization_id: UUID,
        user_id: UUID
    ) -> PaymentResponse:
        """Actualizar pago"""
        payment = self.db.query(Payment).filter(
            and_(
                Payment.id == payment_id,
                Payment.organization_id == organization_id,
                Payment.deleted_at.is_(None)
            )
        ).first()
        
        if not payment:
            raise ResourceNotFound("Payment")
        
        # No permitir actualizar si ya está pagado
        if payment.status == PaymentStatus.PAID.value:
            raise InvalidStatus("Cannot update paid payment")
        
        old_values = self._model_to_dict(payment)
        
        # Actualizar campos
        if request.amount:
            if request.amount <= 0:
                raise InvalidAmount()
            payment.amount = request.amount
        if request.payment_method:
            payment.payment_method = request.payment_method.value
        if request.reference:
            payment.reference = request.reference
        if request.due_date:
            payment.due_date = request.due_date
        if request.notes:
            payment.notes = request.notes
        
        payment.updated_at = datetime.utcnow()
        payment.version += 1
        
        self.db.commit()
        self.db.refresh(payment)
        
        logger.info(f"Payment updated: {payment.id}")
        self._create_audit_log(
            organization_id,
            "PAYMENT",
            payment.id,
            "UPDATE",
            user_id,
            old_values=old_values,
            new_values=self._model_to_dict(payment)
        )
        
        return PaymentResponse.from_orm(payment)
    
    def mark_payment_as_paid(
        self,
        payment_id: UUID,
        request: MarkPaymentPaidRequest,
        organization_id: UUID,
        processed_by: UUID
    ) -> PaymentResponse:
        """Marcar pago como pagado"""
        payment = self.db.query(Payment).filter(
            and_(
                Payment.id == payment_id,
                Payment.organization_id == organization_id,
                Payment.deleted_at.is_(None)
            )
        ).first()
        
        if not payment:
            raise ResourceNotFound("Payment")
        
        old_status = payment.status
        payment.mark_as_paid(
            received_date=request.received_date or datetime.utcnow(),
            confirmation_number=request.confirmation_number,
            notes=request.notes
        )
        payment.processed_by = processed_by
        
        self.db.commit()
        self.db.refresh(payment)
        
        logger.info(f"Payment marked as paid: {payment.id}")
        self._create_audit_log(
            organization_id,
            "PAYMENT",
            payment.id,
            "MARK_PAID",
            processed_by,
            old_values={"status": old_status},
            new_values={"status": payment.status}
        )
        
        return PaymentResponse.from_orm(payment)
    
    def mark_payment_as_failed(
        self,
        payment_id: UUID,
        organization_id: UUID,
        processed_by: UUID,
        reason: Optional[str] = None
    ) -> PaymentResponse:
        """Marcar pago como fallido"""
        payment = self.db.query(Payment).filter(
            and_(
                Payment.id == payment_id,
                Payment.organization_id == organization_id,
                Payment.deleted_at.is_(None)
            )
        ).first()
        
        if not payment:
            raise ResourceNotFound("Payment")
        
        old_status = payment.status
        payment.mark_as_failed(reason)
        
        self.db.commit()
        self.db.refresh(payment)
        
        logger.info(f"Payment marked as failed: {payment.id}")
        self._create_audit_log(
            organization_id,
            "PAYMENT",
            payment.id,
            "MARK_FAILED",
            processed_by,
            old_values={"status": old_status},
            new_values={"status": payment.status, "failure_reason": reason}
        )
        
        return PaymentResponse.from_orm(payment)
    
    def calculate_late_fees(
        self,
        payment_id: UUID,
        organization_id: UUID,
        late_fee_percent: Decimal = Decimal("0.05")
    ) -> Decimal:
        """Calcular recargos por mora"""
        payment = self.db.query(Payment).filter(
            and_(
                Payment.id == payment_id,
                Payment.organization_id == organization_id,
                Payment.deleted_at.is_(None)
            )
        ).first()
        
        if not payment:
            raise ResourceNotFound("Payment")
        
        # Calcular si está atrasado
        if payment.status != PaymentStatus.PENDING.value:
            return Decimal(0)
        
        days_overdue = (datetime.utcnow().date() - payment.due_date).days
        
        if days_overdue <= 0:
            return Decimal(0)
        
        # Aplicar porcentaje de recargo
        late_fee = payment.amount * late_fee_percent
        
        logger.info(f"Late fees calculated for payment {payment.id}: {late_fee}")
        
        return late_fee
    
    def delete_payment(
        self,
        payment_id: UUID,
        organization_id: UUID,
        deleted_by: UUID
    ) -> None:
        """Eliminar pago (soft delete)"""
        payment = self.db.query(Payment).filter(
            and_(
                Payment.id == payment_id,
                Payment.organization_id == organization_id,
                Payment.deleted_at.is_(None)
            )
        ).first()
        
        if not payment:
            raise ResourceNotFound("Payment")
        
        old_values = self._model_to_dict(payment)
        payment.soft_delete()
        
        self.db.commit()
        
        logger.info(f"Payment deleted: {payment.id}")
        self._create_audit_log(
            organization_id,
            "PAYMENT",
            payment.id,
            "DELETE",
            deleted_by,
            old_values=old_values,
            new_values={"deleted_at": str(payment.deleted_at)}
        )
    
    def get_payment_summary(
        self,
        organization_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        member_id: Optional[UUID] = None
    ) -> PaymentSummaryResponse:
        """Obtener resumen de pagos"""
        query = self.db.query(Payment).filter(
            and_(
                Payment.organization_id == organization_id,
                Payment.deleted_at.is_(None)
            )
        )
        
        if start_date:
            query = query.filter(Payment.payment_date >= start_date)
        if end_date:
            query = query.filter(Payment.payment_date <= end_date)
        if member_id:
            query = query.filter(Payment.member_id == member_id)
        
        payments = query.all()
        
        by_status = {}
        by_method = {}
        total_by_month = {}
        
        for payment in payments:
            # By status
            status = payment.status
            if status not in by_status:
                by_status[status] = {"count": 0, "amount": Decimal(0)}
            by_status[status]["count"] += 1
            by_status[status]["amount"] += payment.amount
            
            # By method
            method = payment.payment_method
            if method not in by_method:
                by_method[method] = {"count": 0, "amount": Decimal(0)}
            by_method[method]["count"] += 1
            by_method[method]["amount"] += payment.amount
            
            # By month
            month_key = payment.payment_date.strftime("%Y-%m")
            if month_key not in total_by_month:
                total_by_month[month_key] = Decimal(0)
            total_by_month[month_key] += payment.amount
        
        total_amount = sum(p.amount for p in payments)
        pending_amount = sum(
            p.amount for p in payments if p.status == PaymentStatus.PENDING.value
        )
        paid_amount = sum(
            p.amount for p in payments if p.status == PaymentStatus.PAID.value
        )
        failed_amount = sum(
            p.amount for p in payments if p.status == PaymentStatus.FAILED.value
        )
        
        return PaymentSummaryResponse(
            total_payments=len(payments),
            total_amount=total_amount,
            pending_amount=pending_amount,
            paid_amount=paid_amount,
            failed_amount=failed_amount,
            by_status=by_status,
            by_method=by_method,
            by_month=total_by_month
        )
    
    def _model_to_dict(self, payment: Payment) -> dict:
        """Convertir modelo a diccionario"""
        return {
            "id": str(payment.id),
            "amount": float(payment.amount),
            "payment_method": payment.payment_method,
            "status": payment.status,
            "payment_date": str(payment.payment_date),
            "created_at": str(payment.created_at),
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
