"""
Unit tests for PaymentService
FASE 5.6 - Billing Service Testing
"""

import pytest
from decimal import Decimal
from uuid import uuid4
from datetime import date
from sqlalchemy.orm import Session

from app.services.payment_service import PaymentService
from app.models import PaymentStatus, AuditLog
from app.schemas import CreatePaymentRequest, UpdatePaymentRequest
from app.core.exceptions import (
    ResourceNotFound,
    InvalidAmount,
    MultiTenantViolation
)
from conftest import create_payment_in_db, create_invoice_in_db


class TestPaymentServiceCreate:
    """Test PaymentService.create_payment"""
    
    def test_create_payment_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful payment creation"""
        service = PaymentService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        user_id = uuid4()
        
        request = CreatePaymentRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            member_id=member_id,
            invoice_id=invoice.id,
            amount=Decimal("500.00"),
            currency="USD",
            payment_date=date.today(),
            due_date=date.today(),
            payment_method="BANK_TRANSFER",
            reference="REF-2024-001",
            created_by=user_id
        )
        
        payment = service.create_payment(request)
        
        assert payment.id is not None
        assert payment.amount == Decimal("500.00")
        assert payment.status == PaymentStatus.PENDING.value
        assert payment.organization_id == organization_id
    
    def test_create_payment_invalid_amount(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test payment creation with invalid amount"""
        service = PaymentService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        request = CreatePaymentRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            member_id=member_id,
            invoice_id=invoice.id,
            amount=Decimal("-100.00"),
            currency="USD",
            payment_date=date.today(),
            due_date=date.today(),
            payment_method="BANK_TRANSFER",
            reference="REF-001",
            created_by=uuid4()
        )
        
        with pytest.raises(InvalidAmount):
            service.create_payment(request)
    
    def test_create_payment_zero_amount(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test payment creation with zero amount"""
        service = PaymentService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        request = CreatePaymentRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            member_id=member_id,
            invoice_id=invoice.id,
            amount=Decimal("0.00"),
            currency="USD",
            payment_date=date.today(),
            due_date=date.today(),
            payment_method="BANK_TRANSFER",
            reference="REF-001",
            created_by=uuid4()
        )
        
        with pytest.raises(InvalidAmount):
            service.create_payment(request)
    
    def test_create_payment_audit_log(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test audit log created on payment creation"""
        service = PaymentService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        user_id = uuid4()
        
        request = CreatePaymentRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            member_id=member_id,
            invoice_id=invoice.id,
            amount=Decimal("500.00"),
            currency="USD",
            payment_date=date.today(),
            due_date=date.today(),
            payment_method="BANK_TRANSFER",
            reference="REF-001",
            created_by=user_id
        )
        
        payment = service.create_payment(request)
        
        audit = db_session.query(AuditLog).filter(
            AuditLog.entity_type == "Payment",
            AuditLog.entity_id == payment.id
        ).first()
        
        assert audit is not None
        assert audit.action == "CREATE"


class TestPaymentServiceRead:
    """Test PaymentService.get_payment"""
    
    def test_get_payment_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful payment retrieval"""
        service = PaymentService(db_session)
        payment = create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        retrieved = service.get_payment(payment.id, organization_id)
        
        assert retrieved.id == payment.id
        assert retrieved.amount == payment.amount
    
    def test_get_payment_not_found(self, db_session: Session, organization_id):
        """Test retrieving non-existent payment"""
        service = PaymentService(db_session)
        
        with pytest.raises(ResourceNotFound):
            service.get_payment(uuid4(), organization_id)
    
    def test_get_payment_different_organization(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test multi-tenant isolation"""
        service = PaymentService(db_session)
        payment = create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        different_org = uuid4()
        
        with pytest.raises(MultiTenantViolation):
            service.get_payment(payment.id, different_org)


class TestPaymentServiceList:
    """Test PaymentService.list_payments"""
    
    def test_list_payments_empty(self, db_session: Session, organization_id):
        """Test listing when no payments exist"""
        service = PaymentService(db_session)
        
        payments, total = service.list_payments(organization_id, skip=0, limit=10)
        
        assert len(payments) == 0
        assert total == 0
    
    def test_list_payments_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful payment listing"""
        service = PaymentService(db_session)
        
        create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        payments, total = service.list_payments(organization_id, skip=0, limit=10)
        
        assert len(payments) == 2
        assert total == 2
    
    def test_list_payments_pagination(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test pagination"""
        service = PaymentService(db_session)
        
        for _ in range(5):
            create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        page1, total = service.list_payments(organization_id, skip=0, limit=2)
        page2, _ = service.list_payments(organization_id, skip=2, limit=2)
        
        assert len(page1) == 2
        assert len(page2) == 2
        assert total == 5
    
    def test_list_payments_filter_status(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test filtering by status"""
        service = PaymentService(db_session)
        
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, 
                            status=PaymentStatus.PENDING.value)
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, 
                            status=PaymentStatus.PAID.value)
        
        payments, _ = service.list_payments(
            organization_id, skip=0, limit=10,
            status=PaymentStatus.PAID.value
        )
        
        assert len(payments) == 1
        assert payments[0].status == PaymentStatus.PAID.value
    
    def test_list_payments_multitenant_isolation(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test multitenant isolation in listing"""
        service = PaymentService(db_session)
        
        create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        different_org = uuid4()
        payments, total = service.list_payments(different_org, skip=0, limit=10)
        
        assert len(payments) == 0
        assert total == 0


class TestPaymentServiceUpdate:
    """Test PaymentService.update_payment"""
    
    def test_update_payment_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful payment update"""
        service = PaymentService(db_session)
        payment = create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        update_request = UpdatePaymentRequest(
            amount=Decimal("750.00"),
            payment_method="CREDIT_CARD",
            reference="NEW-REF-001"
        )
        
        updated = service.update_payment(payment.id, organization_id, update_request, uuid4())
        
        assert updated.amount == Decimal("750.00")
        assert updated.payment_method == "CREDIT_CARD"
    
    def test_update_payment_invalid_amount(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test update with invalid amount"""
        service = PaymentService(db_session)
        payment = create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        update_request = UpdatePaymentRequest(amount=Decimal("-100.00"))
        
        with pytest.raises(InvalidAmount):
            service.update_payment(payment.id, organization_id, update_request, uuid4())
    
    def test_update_nonexistent_payment(self, db_session: Session, organization_id):
        """Test updating non-existent payment"""
        service = PaymentService(db_session)
        
        update_request = UpdatePaymentRequest(amount=Decimal("100.00"))
        
        with pytest.raises(ResourceNotFound):
            service.update_payment(uuid4(), organization_id, update_request, uuid4())


class TestPaymentServiceWorkflow:
    """Test PaymentService mark_as_paid workflow"""
    
    def test_mark_payment_as_paid_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful mark as paid"""
        service = PaymentService(db_session)
        payment = create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        marked = service.mark_payment_as_paid(payment.id, organization_id, uuid4())
        
        assert marked.status == PaymentStatus.PAID.value
    
    def test_mark_already_paid_payment(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test marking already paid payment"""
        service = PaymentService(db_session)
        payment = create_payment_in_db(
            db_session, organization_id, condominium_id, member_id,
            status=PaymentStatus.PAID.value
        )
        
        with pytest.raises(Exception):  # Should raise business logic error
            service.mark_payment_as_paid(payment.id, organization_id, uuid4())
    
    def test_mark_payment_calculates_surcharge(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test surcharge calculation on late payment"""
        service = PaymentService(db_session)
        payment = create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        marked = service.mark_payment_as_paid(payment.id, organization_id, uuid4())
        
        # Verify surcharge is calculated if payment is late
        assert marked.surcharge_amount is not None


class TestPaymentServiceDelete:
    """Test PaymentService.delete_payment"""
    
    def test_delete_payment_soft_delete(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test soft delete"""
        service = PaymentService(db_session)
        payment = create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        service.delete_payment(payment.id, organization_id, uuid4())
        
        with pytest.raises(ResourceNotFound):
            service.get_payment(payment.id, organization_id)
    
    def test_delete_nonexistent_payment(self, db_session: Session, organization_id):
        """Test deleting non-existent payment"""
        service = PaymentService(db_session)
        
        with pytest.raises(ResourceNotFound):
            service.delete_payment(uuid4(), organization_id, uuid4())


class TestPaymentServiceSummary:
    """Test PaymentService.get_payments_summary"""
    
    def test_get_summary_empty(self, db_session: Session, organization_id):
        """Test summary with no payments"""
        service = PaymentService(db_session)
        
        summary = service.get_payments_summary(organization_id)
        
        assert summary["total_payments"] == 0
        assert summary["total_amount"] == Decimal("0.00")
    
    def test_get_summary_multiple_payments(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test summary calculation"""
        service = PaymentService(db_session)
        
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, Decimal("100.00"))
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, Decimal("200.00"))
        
        summary = service.get_payments_summary(organization_id)
        
        assert summary["total_payments"] == 2
        assert summary["total_amount"] == Decimal("300.00")
    
    def test_get_summary_by_status(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test summary by status"""
        service = PaymentService(db_session)
        
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("100.00"), PaymentStatus.PENDING.value)
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("200.00"), PaymentStatus.PAID.value)
        
        summary = service.get_payments_summary(organization_id)
        
        assert summary["total_amount"] == Decimal("300.00")
