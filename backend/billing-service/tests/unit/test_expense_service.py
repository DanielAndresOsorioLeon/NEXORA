"""
Unit tests for ExpenseService
FASE 5.6 - Billing Service Testing
"""

import pytest
from decimal import Decimal
from uuid import uuid4
from datetime import date
from sqlalchemy.orm import Session

from app.services.expense_service import ExpenseService
from app.models import ExpenseStatus, AuditLog
from app.schemas import CreateExpenseRequest, UpdateExpenseRequest
from app.core.exceptions import (
    ResourceNotFound,
    InvalidAmount,
    MultiTenantViolation
)
from conftest import (
    create_expense_in_db,
    create_vendor_in_db
)


class TestExpenseServiceCreate:
    """Test ExpenseService.create_expense"""
    
    def test_create_expense_success(self, db_session: Session, organization_id, condominium_id):
        """Test successful expense creation"""
        service = ExpenseService(db_session)
        vendor = create_vendor_in_db(db_session, organization_id)
        user_id = uuid4()
        
        request = CreateExpenseRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            vendor_id=vendor.id,
            category="MAINTENANCE",
            description="Repair service",
            amount=Decimal("250.75"),
            currency="USD",
            expense_date=date.today(),
            due_date=date.today(),
            created_by=user_id
        )
        
        expense = service.create_expense(request)
        
        assert expense.id is not None
        assert expense.amount == Decimal("250.75")
        assert expense.status == ExpenseStatus.PENDING.value
        assert expense.organization_id == organization_id
    
    def test_create_expense_invalid_amount(self, db_session: Session, organization_id, condominium_id):
        """Test expense creation with invalid amount"""
        service = ExpenseService(db_session)
        vendor = create_vendor_in_db(db_session, organization_id)
        
        request = CreateExpenseRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            vendor_id=vendor.id,
            category="MAINTENANCE",
            description="Repair",
            amount=Decimal("-100.00"),  # Invalid negative
            currency="USD",
            expense_date=date.today(),
            due_date=date.today(),
            created_by=uuid4()
        )
        
        with pytest.raises(InvalidAmount):
            service.create_expense(request)
    
    def test_create_expense_zero_amount(self, db_session: Session, organization_id, condominium_id):
        """Test expense creation with zero amount"""
        service = ExpenseService(db_session)
        vendor = create_vendor_in_db(db_session, organization_id)
        
        request = CreateExpenseRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            vendor_id=vendor.id,
            category="MAINTENANCE",
            description="Repair",
            amount=Decimal("0.00"),
            currency="USD",
            expense_date=date.today(),
            due_date=date.today(),
            created_by=uuid4()
        )
        
        with pytest.raises(InvalidAmount):
            service.create_expense(request)
    
    def test_create_expense_vendor_not_found(self, db_session: Session, organization_id, condominium_id):
        """Test expense creation with non-existent vendor"""
        service = ExpenseService(db_session)
        
        request = CreateExpenseRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            vendor_id=uuid4(),  # Non-existent vendor
            category="MAINTENANCE",
            description="Repair",
            amount=Decimal("100.00"),
            currency="USD",
            expense_date=date.today(),
            due_date=date.today(),
            created_by=uuid4()
        )
        
        with pytest.raises(ResourceNotFound):
            service.create_expense(request)
    
    def test_create_expense_audit_log_created(self, db_session: Session, organization_id, condominium_id):
        """Test that audit log entry is created"""
        service = ExpenseService(db_session)
        vendor = create_vendor_in_db(db_session, organization_id)
        user_id = uuid4()
        
        request = CreateExpenseRequest(
            organization_id=organization_id,
            condominium_id=condominium_id,
            vendor_id=vendor.id,
            category="MAINTENANCE",
            description="Repair",
            amount=Decimal("100.00"),
            currency="USD",
            expense_date=date.today(),
            due_date=date.today(),
            created_by=user_id
        )
        
        expense = service.create_expense(request)
        
        audit = db_session.query(AuditLog).filter(
            AuditLog.entity_type == "Expense",
            AuditLog.entity_id == expense.id
        ).first()
        
        assert audit is not None
        assert audit.action == "CREATE"


class TestExpenseServiceRead:
    """Test ExpenseService.get_expense"""
    
    def test_get_expense_success(self, db_session: Session, organization_id, condominium_id):
        """Test successful expense retrieval"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        retrieved = service.get_expense(expense.id, organization_id)
        
        assert retrieved.id == expense.id
        assert retrieved.amount == expense.amount
    
    def test_get_expense_not_found(self, db_session: Session, organization_id):
        """Test retrieving non-existent expense"""
        service = ExpenseService(db_session)
        
        with pytest.raises(ResourceNotFound):
            service.get_expense(uuid4(), organization_id)
    
    def test_get_expense_different_organization(self, db_session: Session, organization_id, condominium_id):
        """Test multi-tenant isolation - cannot access other org's expense"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        different_org = uuid4()
        
        with pytest.raises(MultiTenantViolation):
            service.get_expense(expense.id, different_org)
    
    def test_get_soft_deleted_expense(self, db_session: Session, organization_id, condominium_id):
        """Test cannot retrieve soft-deleted expense"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        service.delete_expense(expense.id, organization_id, uuid4())
        
        with pytest.raises(ResourceNotFound):
            service.get_expense(expense.id, organization_id)


class TestExpenseServiceList:
    """Test ExpenseService.list_expenses"""
    
    def test_list_expenses_empty(self, db_session: Session, organization_id):
        """Test listing expenses when none exist"""
        service = ExpenseService(db_session)
        
        expenses, total = service.list_expenses(organization_id, skip=0, limit=10)
        
        assert len(expenses) == 0
        assert total == 0
    
    def test_list_expenses_success(self, db_session: Session, organization_id, condominium_id):
        """Test successful listing of expenses"""
        service = ExpenseService(db_session)
        vendor_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, Decimal("100.00"))
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, Decimal("200.00"))
        
        expenses, total = service.list_expenses(organization_id, skip=0, limit=10)
        
        assert len(expenses) == 2
        assert total == 2
    
    def test_list_expenses_pagination(self, db_session: Session, organization_id, condominium_id):
        """Test pagination of expenses"""
        service = ExpenseService(db_session)
        vendor_id = uuid4()
        
        for i in range(5):
            create_expense_in_db(db_session, organization_id, condominium_id, vendor_id)
        
        expenses_page1, total = service.list_expenses(organization_id, skip=0, limit=2)
        expenses_page2, _ = service.list_expenses(organization_id, skip=2, limit=2)
        
        assert len(expenses_page1) == 2
        assert len(expenses_page2) == 2
        assert total == 5
    
    def test_list_expenses_filter_status(self, db_session: Session, organization_id, condominium_id):
        """Test filtering expenses by status"""
        service = ExpenseService(db_session)
        vendor_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, 
                            status=ExpenseStatus.PENDING.value)
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, 
                            status=ExpenseStatus.APPROVED.value)
        
        expenses, total = service.list_expenses(
            organization_id, skip=0, limit=10, 
            status=ExpenseStatus.APPROVED.value
        )
        
        assert len(expenses) == 1
        assert expenses[0].status == ExpenseStatus.APPROVED.value
    
    def test_list_expenses_multitenant_isolation(self, db_session: Session, organization_id, condominium_id):
        """Test that listing only shows org's expenses"""
        service = ExpenseService(db_session)
        vendor_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id)
        
        different_org = uuid4()
        expenses, total = service.list_expenses(different_org, skip=0, limit=10)
        
        assert len(expenses) == 0
        assert total == 0
    
    def test_list_expenses_filter_vendor(self, db_session: Session, organization_id, condominium_id):
        """Test filtering expenses by vendor"""
        service = ExpenseService(db_session)
        vendor1 = create_vendor_in_db(db_session, organization_id, name="Vendor 1")
        vendor2 = create_vendor_in_db(db_session, organization_id, name="Vendor 2")
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor1.id)
        create_expense_in_db(db_session, organization_id, condominium_id, vendor2.id)
        
        expenses, total = service.list_expenses(
            organization_id, skip=0, limit=10,
            vendor_id=vendor1.id
        )
        
        assert len(expenses) == 1
        assert expenses[0].vendor_id == vendor1.id


class TestExpenseServiceUpdate:
    """Test ExpenseService.update_expense"""
    
    def test_update_expense_success(self, db_session: Session, organization_id, condominium_id):
        """Test successful expense update"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        update_request = UpdateExpenseRequest(
            category="UTILITIES",
            description="Updated description",
            amount=Decimal("350.00")
        )
        
        updated = service.update_expense(expense.id, organization_id, update_request, uuid4())
        
        assert updated.amount == Decimal("350.00")
        assert updated.category == "UTILITIES"
        assert updated.description == "Updated description"
    
    def test_update_expense_invalid_amount(self, db_session: Session, organization_id, condominium_id):
        """Test update with invalid amount"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        update_request = UpdateExpenseRequest(
            amount=Decimal("-50.00")
        )
        
        with pytest.raises(InvalidAmount):
            service.update_expense(expense.id, organization_id, update_request, uuid4())
    
    def test_update_nonexistent_expense(self, db_session: Session, organization_id):
        """Test updating non-existent expense"""
        service = ExpenseService(db_session)
        
        update_request = UpdateExpenseRequest(amount=Decimal("100.00"))
        
        with pytest.raises(ResourceNotFound):
            service.update_expense(uuid4(), organization_id, update_request, uuid4())
    
    def test_update_expense_audit_log(self, db_session: Session, organization_id, condominium_id):
        """Test that update creates audit log"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        user_id = uuid4()
        
        update_request = UpdateExpenseRequest(amount=Decimal("500.00"))
        service.update_expense(expense.id, organization_id, update_request, user_id)
        
        audit = db_session.query(AuditLog).filter(
            AuditLog.entity_type == "Expense",
            AuditLog.entity_id == expense.id,
            AuditLog.action == "UPDATE"
        ).first()
        
        assert audit is not None


class TestExpenseServiceWorkflow:
    """Test ExpenseService approval workflow"""
    
    def test_approve_expense_success(self, db_session: Session, organization_id, condominium_id):
        """Test successful expense approval"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        approved = service.approve_expense(expense.id, organization_id, uuid4())
        
        assert approved.status == ExpenseStatus.APPROVED.value
    
    def test_approve_already_approved_expense(self, db_session: Session, organization_id, condominium_id):
        """Test approving already approved expense"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(
            db_session, organization_id, condominium_id, uuid4(),
            status=ExpenseStatus.APPROVED.value
        )
        
        # Should handle gracefully or raise appropriate error
        with pytest.raises(Exception):  # Specific error from business logic
            service.approve_expense(expense.id, organization_id, uuid4())
    
    def test_reject_expense_success(self, db_session: Session, organization_id, condominium_id):
        """Test successful expense rejection"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        rejected = service.reject_expense(expense.id, organization_id, "Invalid vendor", uuid4())
        
        assert rejected.status == ExpenseStatus.REJECTED.value
    
    def test_reject_expense_with_reason(self, db_session: Session, organization_id, condominium_id):
        """Test rejection includes reason"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        reason = "Missing invoice"
        
        rejected = service.reject_expense(expense.id, organization_id, reason, uuid4())
        
        assert rejected.rejection_reason == reason


class TestExpenseServiceDelete:
    """Test ExpenseService.delete_expense"""
    
    def test_delete_expense_soft_delete(self, db_session: Session, organization_id, condominium_id):
        """Test soft delete of expense"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        service.delete_expense(expense.id, organization_id, uuid4())
        
        with pytest.raises(ResourceNotFound):
            service.get_expense(expense.id, organization_id)
    
    def test_delete_nonexistent_expense(self, db_session: Session, organization_id):
        """Test deleting non-existent expense"""
        service = ExpenseService(db_session)
        
        with pytest.raises(ResourceNotFound):
            service.delete_expense(uuid4(), organization_id, uuid4())
    
    def test_delete_expense_audit_log(self, db_session: Session, organization_id, condominium_id):
        """Test delete creates audit log"""
        service = ExpenseService(db_session)
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        user_id = uuid4()
        
        service.delete_expense(expense.id, organization_id, user_id)
        
        audit = db_session.query(AuditLog).filter(
            AuditLog.entity_type == "Expense",
            AuditLog.entity_id == expense.id,
            AuditLog.action == "DELETE"
        ).first()
        
        assert audit is not None


class TestExpenseServiceSummary:
    """Test ExpenseService.get_expenses_summary"""
    
    def test_get_summary_empty(self, db_session: Session, organization_id):
        """Test summary with no expenses"""
        service = ExpenseService(db_session)
        
        summary = service.get_expenses_summary(organization_id)
        
        assert summary["total_expenses"] == 0
        assert summary["total_amount"] == Decimal("0.00")
    
    def test_get_summary_multiple_expenses(self, db_session: Session, organization_id, condominium_id):
        """Test summary calculation"""
        service = ExpenseService(db_session)
        vendor_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, Decimal("100.00"))
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, Decimal("200.00"))
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, Decimal("300.00"))
        
        summary = service.get_expenses_summary(organization_id)
        
        assert summary["total_expenses"] == 3
        assert summary["total_amount"] == Decimal("600.00")
    
    def test_get_summary_by_status(self, db_session: Session, organization_id, condominium_id):
        """Test summary breakdown by status"""
        service = ExpenseService(db_session)
        vendor_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, 
                            Decimal("100.00"), ExpenseStatus.PENDING.value)
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, 
                            Decimal("200.00"), ExpenseStatus.APPROVED.value)
        
        summary = service.get_expenses_summary(organization_id)
        
        assert summary["total_amount"] == Decimal("300.00")
        # Check status breakdown if available
        if "by_status" in summary:
            assert summary["by_status"][ExpenseStatus.PENDING.value] == Decimal("100.00")
            assert summary["by_status"][ExpenseStatus.APPROVED.value] == Decimal("200.00")
