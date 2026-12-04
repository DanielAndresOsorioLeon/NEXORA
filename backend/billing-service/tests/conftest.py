"""
pytest configuration - Shared fixtures and test setup
FASE 5.6 - Billing Service Testing
"""

import pytest
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime, date
from uuid import uuid4
from decimal import Decimal

# Import models and schemas
from app.core.database import Base
from app.core.security import create_access_token
from app.models import (
    Expense, Payment, Invoice, Vendor, AuditLog,
    ExpenseStatus, PaymentStatus, InvoiceStatus
)
from app.schemas import (
    CreateExpenseRequest, CreatePaymentRequest,
    CreateInvoiceRequest, CreateVendorRequest
)


# Database setup for testing
@pytest.fixture(scope="session")
def test_db_engine():
    """Create test database engine"""
    # Use SQLite for testing (in-memory)
    DATABASE_URL = "sqlite:///:memory:"
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=False
    )
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    yield engine
    
    # Cleanup
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(test_db_engine):
    """Create a fresh database session for each test"""
    connection = test_db_engine.connect()
    transaction = connection.begin()
    session = sessionmaker(autocommit=False, autoflush=False, bind=connection)()
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


# Test data fixtures
@pytest.fixture
def organization_id():
    """Sample organization ID"""
    return uuid4()


@pytest.fixture
def user_id():
    """Sample user ID"""
    return uuid4()


@pytest.fixture
def condominium_id():
    """Sample condominium ID"""
    return uuid4()


@pytest.fixture
def member_id():
    """Sample member ID"""
    return uuid4()


@pytest.fixture
def test_expense(organization_id, condominium_id, user_id):
    """Sample expense for testing"""
    return CreateExpenseRequest(
        organization_id=organization_id,
        condominium_id=condominium_id,
        vendor_id=uuid4(),
        category="MAINTENANCE",
        description="Plumbing repair",
        amount=Decimal("150.50"),
        currency="USD",
        expense_date=date.today(),
        due_date=date.today(),
        created_by=user_id
    )


@pytest.fixture
def test_payment(organization_id, condominium_id, member_id, user_id):
    """Sample payment for testing"""
    return CreatePaymentRequest(
        organization_id=organization_id,
        condominium_id=condominium_id,
        member_id=member_id,
        invoice_id=uuid4(),
        amount=Decimal("500.00"),
        currency="USD",
        payment_date=date.today(),
        due_date=date.today(),
        payment_method="BANK_TRANSFER",
        reference="REF-2024-001",
        created_by=user_id
    )


@pytest.fixture
def test_invoice(organization_id, condominium_id, member_id, user_id):
    """Sample invoice for testing"""
    return CreateInvoiceRequest(
        organization_id=organization_id,
        condominium_id=condominium_id,
        member_id=member_id,
        description="Monthly administrative fees",
        subtotal=Decimal("1000.00"),
        tax_amount=Decimal("160.00"),
        total_amount=Decimal("1160.00"),
        currency="USD",
        invoice_date=date.today(),
        due_date=date.today(),
        created_by=user_id
    )


@pytest.fixture
def test_vendor(organization_id, user_id):
    """Sample vendor for testing"""
    return CreateVendorRequest(
        organization_id=organization_id,
        name="Acme Plumbing Services",
        contact_person="John Doe",
        email="john@acmeplumbing.com",
        phone="+1-555-0100",
        address="123 Main St",
        city="Springfield",
        state="IL",
        postal_code="62701",
        country="USA",
        rfc="ACM123456XYZ",
        bank_account="1234567890",
        bank_name="First National Bank",
        payment_terms="Net 30",
        tax_id="98-7654321",
        created_by=user_id
    )


@pytest.fixture
def valid_token(user_id, organization_id):
    """Create a valid JWT token for testing"""
    return create_access_token(
        data={
            "sub": str(user_id),
            "org": str(organization_id),
            "role": "ADMIN"
        },
        expires_delta=None
    )


@pytest.fixture
def token_data(user_id, organization_id):
    """Token data for mocking"""
    class TokenData:
        user_id = user_id
        organization_id = organization_id
        role = "ADMIN"
        
    return TokenData()


# Helper functions
def create_expense_in_db(
    db: Session,
    organization_id: str,
    condominium_id: str,
    vendor_id: str,
    amount: Decimal = Decimal("100.00"),
    status: str = ExpenseStatus.PENDING.value,
    **kwargs
) -> Expense:
    """Helper to create expense in database"""
    expense = Expense(
        organization_id=organization_id,
        condominium_id=condominium_id,
        vendor_id=vendor_id,
        category="MAINTENANCE",
        description="Test expense",
        amount=amount,
        currency="USD",
        expense_date=date.today(),
        due_date=date.today(),
        status=status,
        created_by=uuid4(),
        **kwargs
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


def create_payment_in_db(
    db: Session,
    organization_id: str,
    condominium_id: str,
    member_id: str,
    amount: Decimal = Decimal("500.00"),
    status: str = PaymentStatus.PENDING.value,
    **kwargs
) -> Payment:
    """Helper to create payment in database"""
    payment = Payment(
        organization_id=organization_id,
        condominium_id=condominium_id,
        member_id=member_id,
        invoice_id=uuid4(),
        amount=amount,
        currency="USD",
        payment_date=date.today(),
        due_date=date.today(),
        payment_method="BANK_TRANSFER",
        reference="REF-001",
        status=status,
        created_by=uuid4(),
        **kwargs
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


def create_invoice_in_db(
    db: Session,
    organization_id: str,
    condominium_id: str,
    member_id: str,
    total_amount: Decimal = Decimal("1000.00"),
    status: str = InvoiceStatus.DRAFT.value,
    **kwargs
) -> Invoice:
    """Helper to create invoice in database"""
    invoice = Invoice(
        organization_id=organization_id,
        condominium_id=condominium_id,
        member_id=member_id,
        invoice_number=f"INV-{date.today().year}-000001",
        description="Test invoice",
        subtotal=Decimal("900.00"),
        tax_amount=Decimal("100.00"),
        total_amount=total_amount,
        currency="USD",
        invoice_date=date.today(),
        due_date=date.today(),
        status=status,
        created_by=uuid4(),
        **kwargs
    )
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return invoice


def create_vendor_in_db(
    db: Session,
    organization_id: str,
    name: str = "Test Vendor",
    rfc: str = "TEST123456XYZ",
    is_active: bool = True,
    **kwargs
) -> Vendor:
    """Helper to create vendor in database"""
    vendor = Vendor(
        organization_id=organization_id,
        name=name,
        contact_person="Test Contact",
        email=f"vendor-{uuid4()}@test.com",
        phone="+1-555-0100",
        address="123 Test St",
        city="Test City",
        state="TS",
        postal_code="12345",
        country="USA",
        rfc=rfc,
        is_active=is_active,
        created_by=uuid4(),
        **kwargs
    )
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor
