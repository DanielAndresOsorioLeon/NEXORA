"""
Unit tests for VendorService
FASE 5.6 - Billing Service Testing
"""

import pytest
from uuid import uuid4
from sqlalchemy.orm import Session

from app.services.vendor_service import VendorService
from app.models import AuditLog
from app.schemas import CreateVendorRequest, UpdateVendorRequest
from app.core.exceptions import (
    ResourceNotFound,
    MultiTenantViolation,
    DuplicateResource
)
from conftest import create_vendor_in_db


class TestVendorServiceCreate:
    """Test VendorService.create_vendor"""
    
    def test_create_vendor_success(self, db_session: Session, organization_id):
        """Test successful vendor creation"""
        service = VendorService(db_session)
        user_id = uuid4()
        
        request = CreateVendorRequest(
            organization_id=organization_id,
            name="ABC Plumbing",
            contact_person="John Smith",
            email="john@abcplumbing.com",
            phone="+1-555-0100",
            address="456 Oak St",
            city="Springfield",
            state="IL",
            postal_code="62701",
            country="USA",
            rfc="ABC123456XYZ",
            bank_account="9876543210",
            bank_name="State Bank",
            payment_terms="Net 30",
            tax_id="12-3456789",
            created_by=user_id
        )
        
        vendor = service.create_vendor(request)
        
        assert vendor.id is not None
        assert vendor.name == "ABC Plumbing"
        assert vendor.is_active is True
    
    def test_create_vendor_duplicate_rfc(self, db_session: Session, organization_id):
        """Test duplicate RFC detection"""
        service = VendorService(db_session)
        
        create_vendor_in_db(db_session, organization_id, name="Vendor 1", rfc="TEST123")
        
        request = CreateVendorRequest(
            organization_id=organization_id,
            name="Vendor 2",
            contact_person="Contact",
            email="vendor2@test.com",
            phone="+1-555-0200",
            address="789 Elm St",
            city="City",
            state="ST",
            postal_code="12345",
            country="USA",
            rfc="TEST123",  # Duplicate
            bank_account="1111111111",
            bank_name="Bank",
            payment_terms="Net 30",
            tax_id="98-7654321",
            created_by=uuid4()
        )
        
        with pytest.raises(DuplicateResource):
            service.create_vendor(request)
    
    def test_create_vendor_audit_log(self, db_session: Session, organization_id):
        """Test audit log created"""
        service = VendorService(db_session)
        user_id = uuid4()
        
        request = CreateVendorRequest(
            organization_id=organization_id,
            name="Test Vendor",
            contact_person="Contact",
            email="test@vendor.com",
            phone="+1-555-0100",
            address="123 Test St",
            city="Test City",
            state="TS",
            postal_code="12345",
            country="USA",
            rfc="TEST123XYZ",
            bank_account="1234567890",
            bank_name="Test Bank",
            payment_terms="Net 30",
            tax_id="12-3456789",
            created_by=user_id
        )
        
        vendor = service.create_vendor(request)
        
        audit = db_session.query(AuditLog).filter(
            AuditLog.entity_type == "Vendor",
            AuditLog.entity_id == vendor.id
        ).first()
        
        assert audit is not None
        assert audit.action == "CREATE"


class TestVendorServiceRead:
    """Test VendorService.get_vendor"""
    
    def test_get_vendor_success(self, db_session: Session, organization_id):
        """Test successful vendor retrieval"""
        service = VendorService(db_session)
        vendor = create_vendor_in_db(db_session, organization_id)
        
        retrieved = service.get_vendor(vendor.id, organization_id)
        
        assert retrieved.id == vendor.id
        assert retrieved.name == vendor.name
    
    def test_get_vendor_not_found(self, db_session: Session, organization_id):
        """Test retrieving non-existent vendor"""
        service = VendorService(db_session)
        
        with pytest.raises(ResourceNotFound):
            service.get_vendor(uuid4(), organization_id)
    
    def test_get_vendor_different_organization(self, db_session: Session, organization_id):
        """Test multi-tenant isolation"""
        service = VendorService(db_session)
        vendor = create_vendor_in_db(db_session, organization_id)
        different_org = uuid4()
        
        with pytest.raises(MultiTenantViolation):
            service.get_vendor(vendor.id, different_org)


class TestVendorServiceList:
    """Test VendorService.list_vendors"""
    
    def test_list_vendors_empty(self, db_session: Session, organization_id):
        """Test listing when no vendors exist"""
        service = VendorService(db_session)
        
        vendors, total = service.list_vendors(organization_id, skip=0, limit=10)
        
        assert len(vendors) == 0
        assert total == 0
    
    def test_list_vendors_success(self, db_session: Session, organization_id):
        """Test successful vendor listing"""
        service = VendorService(db_session)
        
        create_vendor_in_db(db_session, organization_id, name="Vendor 1")
        create_vendor_in_db(db_session, organization_id, name="Vendor 2")
        
        vendors, total = service.list_vendors(organization_id, skip=0, limit=10)
        
        assert len(vendors) == 2
        assert total == 2
    
    def test_list_vendors_pagination(self, db_session: Session, organization_id):
        """Test pagination"""
        service = VendorService(db_session)
        
        for i in range(5):
            create_vendor_in_db(db_session, organization_id, name=f"Vendor {i}")
        
        page1, total = service.list_vendors(organization_id, skip=0, limit=2)
        page2, _ = service.list_vendors(organization_id, skip=2, limit=2)
        
        assert len(page1) == 2
        assert len(page2) == 2
        assert total == 5
    
    def test_list_vendors_filter_active(self, db_session: Session, organization_id):
        """Test filtering by active status"""
        service = VendorService(db_session)
        
        create_vendor_in_db(db_session, organization_id, name="Active Vendor", is_active=True)
        create_vendor_in_db(db_session, organization_id, name="Inactive Vendor", is_active=False)
        
        vendors, total = service.list_vendors(
            organization_id, skip=0, limit=10,
            is_active=True
        )
        
        assert len(vendors) == 1
        assert vendors[0].is_active is True
    
    def test_list_vendors_multitenant_isolation(self, db_session: Session, organization_id):
        """Test multitenant isolation"""
        service = VendorService(db_session)
        
        create_vendor_in_db(db_session, organization_id)
        
        different_org = uuid4()
        vendors, total = service.list_vendors(different_org, skip=0, limit=10)
        
        assert len(vendors) == 0
        assert total == 0
    
    def test_list_vendors_search_by_name(self, db_session: Session, organization_id):
        """Test searching by name"""
        service = VendorService(db_session)
        
        create_vendor_in_db(db_session, organization_id, name="ABC Plumbing")
        create_vendor_in_db(db_session, organization_id, name="XYZ Electric")
        
        vendors, _ = service.list_vendors(
            organization_id, skip=0, limit=10,
            search="Plumbing"
        )
        
        assert len(vendors) == 1
        assert "Plumbing" in vendors[0].name


class TestVendorServiceUpdate:
    """Test VendorService.update_vendor"""
    
    def test_update_vendor_success(self, db_session: Session, organization_id):
        """Test successful vendor update"""
        service = VendorService(db_session)
        vendor = create_vendor_in_db(db_session, organization_id)
        
        update_request = UpdateVendorRequest(
            name="Updated Name",
            contact_person="New Contact",
            email="newemail@vendor.com"
        )
        
        updated = service.update_vendor(vendor.id, organization_id, update_request, uuid4())
        
        assert updated.name == "Updated Name"
        assert updated.contact_person == "New Contact"
        assert updated.email == "newemail@vendor.com"
    
    def test_update_vendor_duplicate_rfc(self, db_session: Session, organization_id):
        """Test cannot update to duplicate RFC"""
        service = VendorService(db_session)
        vendor1 = create_vendor_in_db(db_session, organization_id, rfc="RFC001")
        vendor2 = create_vendor_in_db(db_session, organization_id, rfc="RFC002")
        
        update_request = UpdateVendorRequest(rfc="RFC001")  # Try to change to vendor1's RFC
        
        with pytest.raises(DuplicateResource):
            service.update_vendor(vendor2.id, organization_id, update_request, uuid4())
    
    def test_update_nonexistent_vendor(self, db_session: Session, organization_id):
        """Test updating non-existent vendor"""
        service = VendorService(db_session)
        
        update_request = UpdateVendorRequest(name="Updated")
        
        with pytest.raises(ResourceNotFound):
            service.update_vendor(uuid4(), organization_id, update_request, uuid4())


class TestVendorServiceActivation:
    """Test VendorService activation/deactivation"""
    
    def test_activate_vendor(self, db_session: Session, organization_id):
        """Test vendor activation"""
        service = VendorService(db_session)
        vendor = create_vendor_in_db(db_session, organization_id, is_active=False)
        
        activated = service.activate_vendor(vendor.id, organization_id, uuid4())
        
        assert activated.is_active is True
    
    def test_deactivate_vendor(self, db_session: Session, organization_id):
        """Test vendor deactivation"""
        service = VendorService(db_session)
        vendor = create_vendor_in_db(db_session, organization_id, is_active=True)
        
        deactivated = service.deactivate_vendor(vendor.id, organization_id, uuid4())
        
        assert deactivated.is_active is False
    
    def test_activate_nonexistent_vendor(self, db_session: Session, organization_id):
        """Test activating non-existent vendor"""
        service = VendorService(db_session)
        
        with pytest.raises(ResourceNotFound):
            service.activate_vendor(uuid4(), organization_id, uuid4())


class TestVendorServiceDelete:
    """Test VendorService.delete_vendor"""
    
    def test_delete_vendor_soft_delete(self, db_session: Session, organization_id):
        """Test soft delete"""
        service = VendorService(db_session)
        vendor = create_vendor_in_db(db_session, organization_id)
        
        service.delete_vendor(vendor.id, organization_id, uuid4())
        
        with pytest.raises(ResourceNotFound):
            service.get_vendor(vendor.id, organization_id)
    
    def test_delete_nonexistent_vendor(self, db_session: Session, organization_id):
        """Test deleting non-existent vendor"""
        service = VendorService(db_session)
        
        with pytest.raises(ResourceNotFound):
            service.delete_vendor(uuid4(), organization_id, uuid4())


class TestVendorServiceStats:
    """Test VendorService.get_vendors_stats"""
    
    def test_get_stats_empty(self, db_session: Session, organization_id):
        """Test stats with no vendors"""
        service = VendorService(db_session)
        
        stats = service.get_vendors_stats(organization_id)
        
        assert stats["total_vendors"] == 0
        assert stats["active_vendors"] == 0
    
    def test_get_stats_mixed_vendors(self, db_session: Session, organization_id):
        """Test stats calculation"""
        service = VendorService(db_session)
        
        create_vendor_in_db(db_session, organization_id, is_active=True)
        create_vendor_in_db(db_session, organization_id, is_active=True)
        create_vendor_in_db(db_session, organization_id, is_active=False)
        
        stats = service.get_vendors_stats(organization_id)
        
        assert stats["total_vendors"] == 3
        assert stats["active_vendors"] == 2
