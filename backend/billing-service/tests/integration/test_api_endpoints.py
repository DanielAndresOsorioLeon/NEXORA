"""
Integration tests for Expense API endpoints
FASE 5.6 - API Endpoint Testing
"""

import pytest
from decimal import Decimal
from uuid import uuid4
from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from conftest import create_expense_in_db, create_vendor_in_db


@pytest.fixture
def client():
    """FastAPI TestClient"""
    return TestClient(app)


class TestExpenseEndpoints:
    """Test Expense API endpoints"""
    
    def test_create_expense_endpoint(self, client: TestClient, db_session: Session, 
                                     organization_id, condominium_id, valid_token):
        """Test POST /expenses"""
        vendor = create_vendor_in_db(db_session, organization_id)
        
        payload = {
            "organization_id": str(organization_id),
            "condominium_id": str(condominium_id),
            "vendor_id": str(vendor.id),
            "category": "MAINTENANCE",
            "description": "Repair service",
            "amount": "250.75",
            "currency": "USD",
            "expense_date": date.today().isoformat(),
            "due_date": date.today().isoformat(),
            "created_by": str(uuid4())
        }
        
        response = client.post(
            "/api/v1/expenses",
            json=payload,
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["total_amount"] == 250.75
    
    def test_get_expense_endpoint(self, client: TestClient, db_session: Session, 
                                  organization_id, condominium_id, valid_token):
        """Test GET /expenses/{id}"""
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        response = client.get(
            f"/api/v1/expenses/{expense.id}",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(expense.id)
    
    def test_list_expenses_endpoint(self, client: TestClient, db_session: Session, 
                                    organization_id, condominium_id, valid_token):
        """Test GET /expenses"""
        vendor_id = uuid4()
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id)
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id)
        
        response = client.get(
            "/api/v1/expenses?skip=0&limit=10",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
    
    def test_update_expense_endpoint(self, client: TestClient, db_session: Session, 
                                     organization_id, condominium_id, valid_token):
        """Test PUT /expenses/{id}"""
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        payload = {
            "description": "Updated description",
            "amount": "350.00"
        }
        
        response = client.put(
            f"/api/v1/expenses/{expense.id}",
            json=payload,
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_amount"] == 350.00
    
    def test_delete_expense_endpoint(self, client: TestClient, db_session: Session, 
                                     organization_id, condominium_id, valid_token):
        """Test DELETE /expenses/{id}"""
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        response = client.delete(
            f"/api/v1/expenses/{expense.id}",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 204
    
    def test_approve_expense_endpoint(self, client: TestClient, db_session: Session, 
                                      organization_id, condominium_id, valid_token):
        """Test POST /expenses/{id}/approve"""
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        response = client.post(
            f"/api/v1/expenses/{expense.id}/approve",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "APPROVED"
    
    def test_reject_expense_endpoint(self, client: TestClient, db_session: Session, 
                                     organization_id, condominium_id, valid_token):
        """Test POST /expenses/{id}/reject"""
        expense = create_expense_in_db(db_session, organization_id, condominium_id, uuid4())
        
        payload = {"reason": "Invalid vendor"}
        
        response = client.post(
            f"/api/v1/expenses/{expense.id}/reject",
            json=payload,
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "REJECTED"
    
    def test_expense_summary_endpoint(self, client: TestClient, db_session: Session, 
                                      organization_id, condominium_id, valid_token):
        """Test GET /expenses/summary"""
        vendor_id = uuid4()
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, Decimal("100.00"))
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id, Decimal("200.00"))
        
        response = client.get(
            "/api/v1/expenses/summary",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_expenses"] == 2


class TestPaymentEndpoints:
    """Test Payment API endpoints"""
    
    def test_create_payment_endpoint(self, client: TestClient, db_session: Session, 
                                     organization_id, condominium_id, member_id, valid_token):
        """Test POST /payments"""
        from conftest import create_invoice_in_db
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        payload = {
            "organization_id": str(organization_id),
            "condominium_id": str(condominium_id),
            "member_id": str(member_id),
            "invoice_id": str(invoice.id),
            "amount": "500.00",
            "currency": "USD",
            "payment_date": date.today().isoformat(),
            "due_date": date.today().isoformat(),
            "payment_method": "BANK_TRANSFER",
            "reference": "REF-001",
            "created_by": str(uuid4())
        }
        
        response = client.post(
            "/api/v1/payments",
            json=payload,
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["total_amount"] == 500.00
    
    def test_list_payments_endpoint(self, client: TestClient, db_session: Session, 
                                    organization_id, condominium_id, member_id, valid_token):
        """Test GET /payments"""
        from conftest import create_payment_in_db
        create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        response = client.get(
            "/api/v1/payments?skip=0&limit=10",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) >= 1
    
    def test_mark_payment_as_paid_endpoint(self, client: TestClient, db_session: Session, 
                                           organization_id, condominium_id, member_id, valid_token):
        """Test POST /payments/{id}/mark-paid"""
        from conftest import create_payment_in_db
        payment = create_payment_in_db(db_session, organization_id, condominium_id, member_id)
        
        response = client.post(
            f"/api/v1/payments/{payment.id}/mark-paid",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "PAID"


class TestInvoiceEndpoints:
    """Test Invoice API endpoints"""
    
    def test_create_invoice_endpoint(self, client: TestClient, db_session: Session, 
                                     organization_id, condominium_id, member_id, valid_token):
        """Test POST /invoices"""
        payload = {
            "organization_id": str(organization_id),
            "condominium_id": str(condominium_id),
            "member_id": str(member_id),
            "description": "Monthly fee",
            "subtotal": "1000.00",
            "tax_amount": "160.00",
            "total_amount": "1160.00",
            "currency": "USD",
            "invoice_date": date.today().isoformat(),
            "due_date": date.today().isoformat(),
            "created_by": str(uuid4())
        }
        
        response = client.post(
            "/api/v1/invoices",
            json=payload,
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["total_amount"] == 1160.00
        assert data["invoice_number"] is not None
    
    def test_send_invoice_endpoint(self, client: TestClient, db_session: Session, 
                                   organization_id, condominium_id, member_id, valid_token):
        """Test POST /invoices/{id}/send"""
        from conftest import create_invoice_in_db
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        response = client.post(
            f"/api/v1/invoices/{invoice.id}/send",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "SENT"
    
    def test_mark_invoice_as_paid_endpoint(self, client: TestClient, db_session: Session, 
                                           organization_id, condominium_id, member_id, valid_token):
        """Test POST /invoices/{id}/mark-paid"""
        from conftest import create_invoice_in_db
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        
        response = client.post(
            f"/api/v1/invoices/{invoice.id}/mark-paid",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "PAID"


class TestVendorEndpoints:
    """Test Vendor API endpoints"""
    
    def test_create_vendor_endpoint(self, client: TestClient, organization_id, valid_token):
        """Test POST /vendors"""
        payload = {
            "organization_id": str(organization_id),
            "name": "ABC Services",
            "contact_person": "John Doe",
            "email": "john@abc.com",
            "phone": "+1-555-0100",
            "address": "123 Main St",
            "city": "City",
            "state": "ST",
            "postal_code": "12345",
            "country": "USA",
            "rfc": "ABC123456XYZ",
            "bank_account": "1234567890",
            "bank_name": "Bank",
            "payment_terms": "Net 30",
            "tax_id": "12-3456789",
            "created_by": str(uuid4())
        }
        
        response = client.post(
            "/api/v1/vendors",
            json=payload,
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "ABC Services"
    
    def test_list_vendors_endpoint(self, client: TestClient, db_session: Session, 
                                   organization_id, valid_token):
        """Test GET /vendors"""
        create_vendor_in_db(db_session, organization_id)
        
        response = client.get(
            "/api/v1/vendors?skip=0&limit=10",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) >= 1
    
    def test_activate_vendor_endpoint(self, client: TestClient, db_session: Session, 
                                      organization_id, valid_token):
        """Test POST /vendors/{id}/activate"""
        vendor = create_vendor_in_db(db_session, organization_id, is_active=False)
        
        response = client.post(
            f"/api/v1/vendors/{vendor.id}/activate",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_active"] is True


class TestReportEndpoints:
    """Test Report API endpoints"""
    
    def test_expenses_report_endpoint(self, client: TestClient, db_session: Session, 
                                      organization_id, condominium_id, valid_token):
        """Test GET /reports/expenses"""
        vendor_id = uuid4()
        create_expense_in_db(db_session, organization_id, condominium_id, vendor_id)
        
        response = client.get(
            "/api/v1/reports/expenses",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "total_amount" in data
    
    def test_payments_report_endpoint(self, client: TestClient, db_session: Session, 
                                      organization_id, valid_token):
        """Test GET /reports/payments"""
        response = client.get(
            "/api/v1/reports/payments",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "total_amount" in data
    
    def test_financial_summary_endpoint(self, client: TestClient, db_session: Session, 
                                        organization_id, valid_token):
        """Test GET /reports/financial-summary"""
        response = client.get(
            "/api/v1/reports/financial-summary",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "total_income" in data
        assert "total_expenses" in data
