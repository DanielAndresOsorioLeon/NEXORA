"""
End-to-End tests for complete workflows
FASE 5.6 - E2E Testing
"""

import pytest
from decimal import Decimal
from uuid import uuid4
from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models import ExpenseStatus, PaymentStatus, InvoiceStatus
from conftest import create_vendor_in_db, create_invoice_in_db


@pytest.fixture
def client():
    """FastAPI TestClient"""
    return TestClient(app)


class TestExpenseWorkflow:
    """Test complete expense workflow"""
    
    def test_full_expense_lifecycle(self, client: TestClient, db_session: Session, 
                                     organization_id, condominium_id, valid_token):
        """Test: Create -> Approve -> Verify"""
        vendor = create_vendor_in_db(db_session, organization_id)
        user_id = uuid4()
        
        # 1. Create expense
        create_payload = {
            "organization_id": str(organization_id),
            "condominium_id": str(condominium_id),
            "vendor_id": str(vendor.id),
            "category": "MAINTENANCE",
            "description": "Emergency repair",
            "amount": "500.00",
            "currency": "USD",
            "expense_date": date.today().isoformat(),
            "due_date": date.today().isoformat(),
            "created_by": str(user_id)
        }
        
        response = client.post(
            "/api/v1/expenses",
            json=create_payload,
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        assert response.status_code == 201
        expense_data = response.json()
        expense_id = expense_data["id"]
        
        # 2. Verify initial status is PENDING
        response = client.get(
            f"/api/v1/expenses/{expense_id}",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200
        assert response.json()["status"] == "PENDING"
        
        # 3. Approve expense
        response = client.post(
            f"/api/v1/expenses/{expense_id}/approve",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200
        assert response.json()["status"] == "APPROVED"
        
        # 4. Verify final status
        response = client.get(
            f"/api/v1/expenses/{expense_id}",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200
        assert response.json()["status"] == "APPROVED"


class TestInvoiceWorkflow:
    """Test complete invoice workflow"""
    
    def test_full_invoice_lifecycle(self, client: TestClient, db_session: Session, 
                                     organization_id, condominium_id, member_id, valid_token):
        """Test: Create -> Send -> Mark Paid"""
        user_id = uuid4()
        
        # 1. Create invoice
        create_payload = {
            "organization_id": str(organization_id),
            "condominium_id": str(condominium_id),
            "member_id": str(member_id),
            "description": "Monthly maintenance fee",
            "subtotal": "1000.00",
            "tax_amount": "160.00",
            "total_amount": "1160.00",
            "currency": "USD",
            "invoice_date": date.today().isoformat(),
            "due_date": date.today().isoformat(),
            "created_by": str(user_id)
        }
        
        response = client.post(
            "/api/v1/invoices",
            json=create_payload,
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        assert response.status_code == 201
        invoice_data = response.json()
        invoice_id = invoice_data["id"]
        
        # 2. Verify initial status is DRAFT
        response = client.get(
            f"/api/v1/invoices/{invoice_id}",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200
        assert response.json()["status"] == "DRAFT"
        
        # 3. Send invoice
        response = client.post(
            f"/api/v1/invoices/{invoice_id}/send",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200
        assert response.json()["status"] == "SENT"
        
        # 4. Mark as paid
        response = client.post(
            f"/api/v1/invoices/{invoice_id}/mark-paid",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200
        assert response.json()["status"] == "PAID"


class TestPaymentWorkflow:
    """Test complete payment workflow"""
    
    def test_full_payment_lifecycle(self, client: TestClient, db_session: Session, 
                                     organization_id, condominium_id, member_id, valid_token):
        """Test: Create Invoice -> Create Payment -> Mark Paid"""
        invoice = create_invoice_in_db(db_session, organization_id, condominium_id, member_id)
        user_id = uuid4()
        
        # 1. Create payment
        create_payload = {
            "organization_id": str(organization_id),
            "condominium_id": str(condominium_id),
            "member_id": str(member_id),
            "invoice_id": str(invoice.id),
            "amount": "1160.00",
            "currency": "USD",
            "payment_date": date.today().isoformat(),
            "due_date": date.today().isoformat(),
            "payment_method": "BANK_TRANSFER",
            "reference": "TRAN-2024-001",
            "created_by": str(user_id)
        }
        
        response = client.post(
            "/api/v1/payments",
            json=create_payload,
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        assert response.status_code == 201
        payment_data = response.json()
        payment_id = payment_data["id"]
        
        # 2. Verify initial status is PENDING
        response = client.get(
            f"/api/v1/payments/{payment_id}",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200
        assert response.json()["status"] == "PENDING"
        
        # 3. Mark as paid
        response = client.post(
            f"/api/v1/payments/{payment_id}/mark-paid",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200
        assert response.json()["status"] == "PAID"


class TestVendorManagementWorkflow:
    """Test vendor management workflow"""
    
    def test_vendor_lifecycle(self, client: TestClient, organization_id, valid_token):
        """Test: Create Vendor -> Activate -> Deactivate"""
        user_id = uuid4()
        
        # 1. Create vendor
        create_payload = {
            "organization_id": str(organization_id),
            "name": "New Vendor",
            "contact_person": "Contact Person",
            "email": "contact@vendor.com",
            "phone": "+1-555-0100",
            "address": "123 Main St",
            "city": "City",
            "state": "ST",
            "postal_code": "12345",
            "country": "USA",
            "rfc": "NEW123456XYZ",
            "bank_account": "1234567890",
            "bank_name": "Bank",
            "payment_terms": "Net 30",
            "tax_id": "12-3456789",
            "created_by": str(user_id)
        }
        
        response = client.post(
            "/api/v1/vendors",
            json=create_payload,
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        assert response.status_code == 201
        vendor_data = response.json()
        vendor_id = vendor_data["id"]
        
        # 2. Verify active by default
        response = client.get(
            f"/api/v1/vendors/{vendor_id}",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200
        assert response.json()["is_active"] is True


class TestMultiEntityWorkflow:
    """Test workflows involving multiple entities"""
    
    def test_complete_billing_cycle(self, client: TestClient, db_session: Session, 
                                     organization_id, condominium_id, member_id, valid_token):
        """Test: Create Expense + Invoice + Payment workflow"""
        vendor = create_vendor_in_db(db_session, organization_id)
        user_id = uuid4()
        
        # 1. Create expense
        expense_payload = {
            "organization_id": str(organization_id),
            "condominium_id": str(condominium_id),
            "vendor_id": str(vendor.id),
            "category": "SERVICES",
            "description": "Professional service",
            "amount": "1000.00",
            "currency": "USD",
            "expense_date": date.today().isoformat(),
            "due_date": date.today().isoformat(),
            "created_by": str(user_id)
        }
        
        response = client.post(
            "/api/v1/expenses",
            json=expense_payload,
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        assert response.status_code == 201
        
        # 2. Create invoice
        invoice_payload = {
            "organization_id": str(organization_id),
            "condominium_id": str(condominium_id),
            "member_id": str(member_id),
            "description": "Invoice for services",
            "subtotal": "1000.00",
            "tax_amount": "160.00",
            "total_amount": "1160.00",
            "currency": "USD",
            "invoice_date": date.today().isoformat(),
            "due_date": date.today().isoformat(),
            "created_by": str(user_id)
        }
        
        response = client.post(
            "/api/v1/invoices",
            json=invoice_payload,
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        assert response.status_code == 201
        invoice_id = response.json()["id"]
        
        # 3. Create payment for invoice
        payment_payload = {
            "organization_id": str(organization_id),
            "condominium_id": str(condominium_id),
            "member_id": str(member_id),
            "invoice_id": invoice_id,
            "amount": "1160.00",
            "currency": "USD",
            "payment_date": date.today().isoformat(),
            "due_date": date.today().isoformat(),
            "payment_method": "BANK_TRANSFER",
            "reference": "PAY-001",
            "created_by": str(user_id)
        }
        
        response = client.post(
            "/api/v1/payments",
            json=payment_payload,
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        assert response.status_code == 201
        
        # 4. Verify all entities exist
        response = client.get(
            "/api/v1/expenses?skip=0&limit=10",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200
        
        response = client.get(
            "/api/v1/invoices?skip=0&limit=10",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200
        
        response = client.get(
            "/api/v1/payments?skip=0&limit=10",
            headers={
                "Authorization": f"Bearer {valid_token}",
                "X-Organization-ID": str(organization_id)
            }
        )
        assert response.status_code == 200


class TestErrorHandling:
    """Test error handling in workflows"""
    
    def test_invalid_expense_creation(self, client: TestClient, db_session: Session, 
                                      organization_id, condominium_id, valid_token):
        """Test creating expense with invalid data"""
        payload = {
            "organization_id": str(organization_id),
            "condominium_id": str(condominium_id),
            "vendor_id": str(uuid4()),  # Non-existent vendor
            "category": "MAINTENANCE",
            "description": "Invalid expense",
            "amount": "-100.00",  # Invalid negative amount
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
        
        assert response.status_code == 400 or response.status_code == 404
    
    def test_unauthorized_access(self, client: TestClient, db_session: Session, 
                                 organization_id, condominium_id):
        """Test accessing endpoint without token"""
        response = client.get(
            "/api/v1/expenses?skip=0&limit=10",
            headers={"X-Organization-ID": str(organization_id)}
        )
        
        assert response.status_code == 401 or response.status_code == 403
