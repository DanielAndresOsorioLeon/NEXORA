"""
Unit tests for InvoiceService
FASE 5.6 - Billing Service Testing
"""

import pytest
from decimal import Decimal
from uuid import uuid4
from datetime import date
from sqlalchemy.orm import Session

from app.services.invoice_service import InvoiceService
from app.models import InvoiceStatus, AuditLog
from app.schemas import CreateInvoiceRequest, UpdateInvoiceRequest
from app.core.exceptions import (
    ResourceNotFound,
    InvalidAmount,
    MultiTenantViolation
)
from conftest import create_invoice_in_db


class TestInvoiceServiceCreate:
    """Test InvoiceService.create_invoice"""
    
    def test_create_invoice_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful invoice creation"""
        service = InvoiceService(db_session)
        user_id = uuid4()
        
        request = CreateInvoiceRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            member_id=member_id,
            description="Monthly admin fee",
            subtotal=Decimal("1000.00"),
            tax_amount=Decimal("160.00"),
            total_amount=Decimal("1160.00"),
            currency="USD",
            invoice_date=date.today(),
            due_date=date.today(),
            created_by=user_id
        )
        
        invoice = service.create_invoice(request)
        
        assert invoice.id is not None
        assert invoice.total_amount == Decimal("1160.00")
        assert invoice.status == InvoiceStatus.DRAFT.value
        assert invoice.invoice_number is not None
    
    def test_create_invoice_invalid_amount(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test invoice creation with invalid amount"""
        service = InvoiceService(db_session)
        
        request = CreateInvoiceRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            member_id=member_id,
            description="Monthly fee",
            subtotal=Decimal("-100.00"),
            tax_amount=Decimal("0.00"),
            total_amount=Decimal("-100.00"),
            currency="USD",
            invoice_date=date.today(),
            due_date=date.today(),
            created_by=uuid4()
        )
        
        with pytest.raises(InvalidAmount):
            service.create_invoice(request)
    
    def test_create_invoice_generates_number(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test automatic invoice numbering"""
        service = InvoiceService(db_session)
        
        request = CreateInvoiceRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            member_id=member_id,
            description="Invoice 1",
            subtotal=Decimal("1000.00"),
            tax_amount=Decimal("160.00"),
            total_amount=Decimal("1160.00"),
            currency="USD",
            invoice_date=date.today(),
            due_date=date.today(),
            created_by=uuid4()
        )
        
        invoice1 = service.create_invoice(request)
        invoice2 = service.create_invoice(request)
        
        # Invoice numbers should be different
        assert invoice1.invoice_number != invoice2.invoice_number
        # Format should follow pattern
        assert invoice1.invoice_number.startswith("INV-")
    
    def test_create_invoice_audit_log(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test audit log created"""
        service = InvoiceService(db_session)
        user_id = uuid4()
        
        request = CreateInvoiceRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            member_id=member_id,
            description="Test invoice",
            subtotal=Decimal("1000.00"),
            tax_amount=Decimal("160.00"),
            total_amount=Decimal("1160.00"),
            currency="USD",
            invoice_date=date.today(),
            due_date=date.today(),
            created_by=user_id
        )
        
        invoice = service.create_invoice(request)
        
        audit = db_session.query(AuditLog).filter(
            AuditLog.entity_type == "Invoice",
            AuditLog.entity_id == invoice.id
        ).first()
        
        assert audit is not None
        assert audit.action == "CREATE"


class TestInvoiceServiceRead:
    """Test InvoiceService.get_invoice"""
    
    def test_get_invoice_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful invoice retrieval"""
        service = InvoiceService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        retrieved = service.get_invoice(invoice.id, organization_id)
        
        assert retrieved.id == invoice.id
        assert retrieved.total_amount == invoice.total_amount
    
    def test_get_invoice_not_found(self, db_session: Session, organization_id):
        """Test retrieving non-existent invoice"""
        service = InvoiceService(db_session)
        
        with pytest.raises(ResourceNotFound):
            service.get_invoice(uuid4(), organization_id)
    
    def test_get_invoice_different_organization(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test multi-tenant isolation"""
        service = InvoiceService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        different_org = uuid4()
        
        with pytest.raises(MultiTenantViolation):
            service.get_invoice(invoice.id, different_org)


class TestInvoiceServiceList:
    """Test InvoiceService.list_invoices"""
    
    def test_list_invoices_empty(self, db_session: Session, organization_id):
        """Test listing when no invoices exist"""
        service = InvoiceService(db_session)
        
        invoices, total = service.list_invoices(organization_id, skip=0, limit=10)
        
        assert len(invoices) == 0
        assert total == 0
    
    def test_list_invoices_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful invoice listing"""
        service = InvoiceService(db_session)
        
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        invoices, total = service.list_invoices(organization_id, skip=0, limit=10)
        
        assert len(invoices) == 2
        assert total == 2
    
    def test_list_invoices_pagination(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test pagination"""
        service = InvoiceService(db_session)
        
        for _ in range(5):
            create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        page1, total = service.list_invoices(organization_id, skip=0, limit=2)
        page2, _ = service.list_invoices(organization_id, skip=2, limit=2)
        
        assert len(page1) == 2
        assert len(page2) == 2
        assert total == 5
    
    def test_list_invoices_filter_status(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test filtering by status"""
        service = InvoiceService(db_session)
        
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, 
                            status=InvoiceStatus.DRAFT.value)
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, 
                            status=InvoiceStatus.SENT.value)
        
        invoices, _ = service.list_invoices(
            organization_id, skip=0, limit=10,
            status=InvoiceStatus.SENT.value
        )
        
        assert len(invoices) == 1
        assert invoices[0].status == InvoiceStatus.SENT.value
    
    def test_list_invoices_multitenant_isolation(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test multitenant isolation"""
        service = InvoiceService(db_session)
        
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        different_org = uuid4()
        invoices, total = service.list_invoices(different_org, skip=0, limit=10)
        
        assert len(invoices) == 0
        assert total == 0
    
    def test_list_invoices_filter_member(self, db_session: Session, organization_id, condominium_id):
        """Test filtering by member"""
        service = InvoiceService(db_session)
        member1 = uuid4()
        member2 = uuid4()
        
        create_invoice_in_db(db_session, organization_id, condominium_id, member1)
        create_invoice_in_db(db_session, organization_id, condominium_id, member2)
        
        invoices, _ = service.list_invoices(
            organization_id, skip=0, limit=10,
            member_id=member1
        )
        
        assert len(invoices) == 1
        assert invoices[0].member_id == member1


class TestInvoiceServiceUpdate:
    """Test InvoiceService.update_invoice"""
    
    def test_update_invoice_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful invoice update"""
        service = InvoiceService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        update_request = UpdateInvoiceRequest(
            description="Updated description",
            subtotal=Decimal("1500.00"),
            tax_amount=Decimal("240.00"),
            total_amount=Decimal("1740.00")
        )
        
        updated = service.update_invoice(invoice.id, organization_id, update_request, uuid4())
        
        assert updated.total_amount == Decimal("1740.00")
        assert updated.description == "Updated description"
    
    def test_update_invoice_invalid_amount(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test update with invalid amount"""
        service = InvoiceService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        update_request = UpdateInvoiceRequest(total_amount=Decimal("-100.00"))
        
        with pytest.raises(InvalidAmount):
            service.update_invoice(invoice.id, organization_id, update_request, uuid4())
    
    def test_update_nonexistent_invoice(self, db_session: Session, organization_id):
        """Test updating non-existent invoice"""
        service = InvoiceService(db_session)
        
        update_request = UpdateInvoiceRequest(description="Updated")
        
        with pytest.raises(ResourceNotFound):
            service.update_invoice(uuid4(), organization_id, update_request, uuid4())


class TestInvoiceServiceWorkflow:
    """Test InvoiceService workflow (send, mark paid, etc.)"""
    
    def test_send_invoice_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful invoice sending"""
        service = InvoiceService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        sent = service.send_invoice(invoice.id, organization_id, uuid4())
        
        assert sent.status == InvoiceStatus.SENT.value
    
    def test_mark_invoice_as_paid(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test marking invoice as paid"""
        service = InvoiceService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        paid = service.mark_invoice_as_paid(invoice.id, organization_id, uuid4())
        
        assert paid.status == InvoiceStatus.PAID.value
    
    def test_cancel_invoice(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test invoice cancellation"""
        service = InvoiceService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        cancelled = service.cancel_invoice(invoice.id, organization_id, "No longer needed", uuid4())
        
        assert cancelled.status == InvoiceStatus.CANCELLED.value
    
    def test_send_invoice_email(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test invoice email sending"""
        service = InvoiceService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        # Should execute without error
        result = service.send_invoice_email(invoice.id, organization_id, "recipient@example.com")
        
        assert result is not None


class TestInvoiceServiceDelete:
    """Test InvoiceService.delete_invoice"""
    
    def test_delete_invoice_soft_delete(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test soft delete"""
        service = InvoiceService(db_session)
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        service.delete_invoice(invoice.id, organization_id, uuid4())
        
        with pytest.raises(ResourceNotFound):
            service.get_invoice(invoice.id, organization_id)
    
    def test_delete_nonexistent_invoice(self, db_session: Session, organization_id):
        """Test deleting non-existent invoice"""
        service = InvoiceService(db_session)
        
        with pytest.raises(ResourceNotFound):
            service.delete_invoice(uuid4(), organization_id, uuid4())


class TestInvoiceServiceSummary:
    """Test InvoiceService.get_invoices_summary"""
    
    def test_get_summary_empty(self, db_session: Session, organization_id):
        """Test summary with no invoices"""
        service = InvoiceService(db_session)
        
        summary = service.get_invoices_summary(organization_id)
        
        assert summary["total_invoices"] == 0
        assert summary["total_amount"] == Decimal("0.00")
    
    def test_get_summary_multiple_invoices(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test summary calculation"""
        service = InvoiceService(db_session)
        
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("1000.00"))
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("2000.00"))
        
        summary = service.get_invoices_summary(organization_id)
        
        assert summary["total_invoices"] == 2
        assert summary["total_amount"] == Decimal("3000.00")
    
    def test_get_summary_by_status(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test summary by status"""
        service = InvoiceService(db_session)
        
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("1000.00"), InvoiceStatus.DRAFT.value)
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("2000.00"), InvoiceStatus.SENT.value)
        
        summary = service.get_invoices_summary(organization_id)
        
        assert summary["total_amount"] == Decimal("3000.00")
