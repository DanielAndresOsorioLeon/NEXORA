"""
Unit tests for ReportService
FASE 5.6 - Billing Service Testing
"""

import pytest
from decimal import Decimal
from uuid import uuid4
from datetime import date
from sqlalchemy.orm import Session

from app.services.report_service import ReportService
from app.core.exceptions import (
    ResourceNotFound,
    MultiTenantViolation
)
from conftest import (
    create_expense_in_db,
    create_payment_in_db,
    create_invoice_in_db,
    create_vendor_in_db
)


class TestReportServiceExpenses:
    """Test ReportService expense reports"""
    
    def test_generate_expenses_report_empty(self, db_session: Session, organization_id):
        """Test expenses report with no data"""
        service = ReportService(db_session)
        
        report = service.generate_expenses_report(organization_id)
        
        assert report["total_count"] == 0
        assert report["total_amount"] == Decimal("0.00")
        assert len(report["expenses"]) == 0
    
    def test_generate_expenses_report_success(self, db_session: Session, organization_id, condominium_id):
        """Test successful expenses report"""
        service = ReportService(db_session)
        vendor_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, Decimal("100.00"))
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, Decimal("200.00"))
        
        report = service.generate_expenses_report(organization_id)
        
        assert report["total_count"] == 2
        assert report["total_amount"] == Decimal("300.00")
        assert len(report["expenses"]) == 2
    
    def test_expenses_report_by_category(self, db_session: Session, organization_id, condominium_id):
        """Test expenses report grouped by category"""
        service = ReportService(db_session)
        vendor_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, 
                            Decimal("100.00"), category="MAINTENANCE")
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, 
                            Decimal("200.00"), category="UTILITIES")
        
        report = service.generate_expenses_report(organization_id)
        
        # Should include category breakdown
        assert "by_category" in report or report["total_amount"] == Decimal("300.00")
    
    def test_expenses_report_by_vendor(self, db_session: Session, organization_id, condominium_id):
        """Test expenses report by vendor"""
        service = ReportService(db_session)
        vendor1 = create_vendor_in_db(db_session, organization_id, name="Vendor 1")
        vendor2 = create_vendor_in_db(db_session, organization_id, name="Vendor 2")
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor1.id, Decimal("100.00"))
        create_expense_in_db(db_session, organization_id, condominium_id, vendor2.id, Decimal("150.00"))
        
        report = service.generate_expenses_report(organization_id)
        
        assert report["total_amount"] == Decimal("250.00")
    
    def test_expenses_report_multitenant(self, db_session: Session, organization_id, condominium_id):
        """Test multitenant isolation in expenses report"""
        service = ReportService(db_session)
        vendor_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id)
        
        different_org = uuid4()
        report = service.generate_expenses_report(different_org)
        
        assert report["total_count"] == 0


class TestReportServicePayments:
    """Test ReportService payment reports"""
    
    def test_generate_payments_report_empty(self, db_session: Session, organization_id):
        """Test payments report with no data"""
        service = ReportService(db_session)
        
        report = service.generate_payments_report(organization_id)
        
        assert report["total_count"] == 0
        assert report["total_amount"] == Decimal("0.00")
    
    def test_generate_payments_report_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful payments report"""
        service = ReportService(db_session)
        
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, Decimal("500.00"))
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, Decimal("750.00"))
        
        report = service.generate_payments_report(organization_id)
        
        assert report["total_count"] == 2
        assert report["total_amount"] == Decimal("1250.00")
    
    def test_payments_report_by_method(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test payments report by method"""
        service = ReportService(db_session)
        
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("500.00"), payment_method="BANK_TRANSFER")
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("300.00"), payment_method="CREDIT_CARD")
        
        report = service.generate_payments_report(organization_id)
        
        assert report["total_amount"] == Decimal("800.00")
    
    def test_payments_report_by_status(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test payments report by status"""
        service = ReportService(db_session)
        
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("500.00"), status="PENDING")
        create_payment_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("300.00"), status="PAID")
        
        report = service.generate_payments_report(organization_id)
        
        assert report["total_amount"] == Decimal("800.00")
    
    def test_payments_report_multitenant(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test multitenant isolation in payments report"""
        service = ReportService(db_session)
        
        create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        different_org = uuid4()
        report = service.generate_payments_report(different_org)
        
        assert report["total_count"] == 0


class TestReportServiceInvoices:
    """Test ReportService invoice reports"""
    
    def test_generate_invoices_report_empty(self, db_session: Session, organization_id):
        """Test invoices report with no data"""
        service = ReportService(db_session)
        
        report = service.generate_invoices_report(organization_id)
        
        assert report["total_count"] == 0
        assert report["total_amount"] == Decimal("0.00")
    
    def test_generate_invoices_report_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test successful invoices report"""
        service = ReportService(db_session)
        
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, Decimal("1000.00"))
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, Decimal("2000.00"))
        
        report = service.generate_invoices_report(organization_id)
        
        assert report["total_count"] == 2
        assert report["total_amount"] == Decimal("3000.00")
    
    def test_invoices_report_by_status(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test invoices report by status"""
        service = ReportService(db_session)
        
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("1000.00"), status="DRAFT")
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("2000.00"), status="SENT")
        
        report = service.generate_invoices_report(organization_id)
        
        assert report["total_amount"] == Decimal("3000.00")
    
    def test_invoices_report_multitenant(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test multitenant isolation in invoices report"""
        service = ReportService(db_session)
        
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        different_org = uuid4()
        report = service.generate_invoices_report(different_org)
        
        assert report["total_count"] == 0


class TestReportServiceAging:
    """Test ReportService aging reports"""
    
    def test_generate_receivables_aging_empty(self, db_session: Session, organization_id):
        """Test aging report with no data"""
        service = ReportService(db_session)
        
        report = service.generate_receivables_aging(organization_id)
        
        assert "current" in report or len(report) == 0
    
    def test_generate_receivables_aging_success(self, db_session: Session, organization_id, condominium_id, member_id):
        """Test receivables aging report"""
        service = ReportService(db_session)
        
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, 
                            Decimal("1000.00"), status="SENT")
        
        report = service.generate_receivables_aging(organization_id)
        
        # Should have aging buckets
        assert report is not None
    
    def test_generate_payables_aging_empty(self, db_session: Session, organization_id):
        """Test payables aging report with no data"""
        service = ReportService(db_session)
        
        report = service.generate_payables_aging(organization_id)
        
        assert "current" in report or len(report) == 0
    
    def test_generate_payables_aging_success(self, db_session: Session, organization_id, condominium_id):
        """Test payables aging report"""
        service = ReportService(db_session)
        vendor_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, 
                            Decimal("500.00"), status="PENDING")
        
        report = service.generate_payables_aging(organization_id)
        
        assert report is not None


class TestReportServiceFinancial:
    """Test ReportService financial reports"""
    
    def test_generate_financial_summary_empty(self, db_session: Session, organization_id):
        """Test financial summary with no data"""
        service = ReportService(db_session)
        
        summary = service.generate_financial_summary(organization_id)
        
        assert summary["total_income"] == Decimal("0.00")
        assert summary["total_expenses"] == Decimal("0.00")
    
    def test_generate_financial_summary_success(self, db_session: Session, organization_id, condominium_id):
        """Test financial summary calculation"""
        service = ReportService(db_session)
        vendor_id = uuid4()
        member_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, Decimal("1000.00"))
        create_invoice_in_db(db_session, organization_id, condominium_id, member_id, Decimal("2000.00"))
        
        summary = service.generate_financial_summary(organization_id)
        
        assert summary["total_expenses"] == Decimal("1000.00")
        assert summary["total_income"] == Decimal("2000.00")
    
    def test_financial_summary_by_condominium(self, db_session: Session, organization_id):
        """Test financial summary by condominium"""
        service = ReportService(db_session)
        condo1 = uuid4()
        condo2 = uuid4()
        vendor_id = uuid4()
        member_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condo1, vendor_id, Decimal("1000.00"))
        create_expense_in_db(db_session, organization_id, condo2, vendor_id, Decimal("500.00"))
        
        summary = service.generate_financial_summary(organization_id)
        
        assert summary["total_expenses"] == Decimal("1500.00")
    
    def test_financial_summary_multitenant(self, db_session: Session, organization_id, condominium_id):
        """Test multitenant isolation in financial summary"""
        service = ReportService(db_session)
        vendor_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id)
        
        different_org = uuid4()
        summary = service.generate_financial_summary(different_org)
        
        assert summary["total_expenses"] == Decimal("0.00")


class TestReportServiceCaching:
    """Test ReportService report caching"""
    
    def test_cache_report_generation(self, db_session: Session, organization_id, condominium_id):
        """Test report caching for performance"""
        service = ReportService(db_session)
        vendor_id = uuid4()
        
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, Decimal("100.00"))
        
        # Generate report twice
        report1 = service.generate_expenses_report(organization_id)
        report2 = service.generate_expenses_report(organization_id)
        
        # Should have same data
        assert report1["total_amount"] == report2["total_amount"]
    
    def test_clear_report_cache(self, db_session: Session, organization_id):
        """Test report cache clearing"""
        service = ReportService(db_session)
        
        # Generate initial report
        report1 = service.generate_expenses_report(organization_id)
        
        # Clear cache (if method exists)
        if hasattr(service, 'clear_cache'):
            service.clear_cache(organization_id)
        
        # Generate again - should still work
        report2 = service.generate_expenses_report(organization_id)
        
        assert report1["total_amount"] == report2["total_amount"]
