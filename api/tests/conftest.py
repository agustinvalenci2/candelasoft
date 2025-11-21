import pytest


@pytest.fixture
def admin_user(db):
    """Create an admin user for testing"""
    from django.contrib.auth import get_user_model

    User = get_user_model()
    return User.objects.create_user(
        username="admin_test",
        email="admin@test.com",
        password="testpass123",
        first_name="Admin",
        last_name="Test",
        department="IT",
        role="admin",
    )


@pytest.fixture
def manager_user(db):
    """Create a manager user for testing"""
    from django.contrib.auth import get_user_model

    User = get_user_model()
    return User.objects.create_user(
        username="manager_test",
        email="manager@test.com",
        password="testpass123",
        first_name="Manager",
        last_name="Test",
        department="IT",
        role="manager",
    )


@pytest.fixture
def employee_user(db):
    """Create an employee user for testing"""
    from django.contrib.auth import get_user_model

    User = get_user_model()
    return User.objects.create_user(
        username="employee_test",
        email="employee@test.com",
        password="testpass123",
        first_name="Employee",
        last_name="Test",
        department="IT",
        role="employee",
    )


@pytest.fixture
def employee_user_sales(db):
    """Create an employee user from Sales department for testing"""
    from django.contrib.auth import get_user_model

    User = get_user_model()
    return User.objects.create_user(
        username="employee_sales",
        email="sales@test.com",
        password="testpass123",
        first_name="Sales",
        last_name="Employee",
        department="Sales",
        role="employee",
    )


@pytest.fixture
def system_erp(db):
    """Create an ERP system for testing"""
    from api.models import System

    return System.objects.create(name="ERP System", code="ERP-001", criticality="high")


@pytest.fixture
def system_crm(db):
    """Create a CRM system for testing"""
    from api.models import System

    return System.objects.create(
        name="CRM System", code="CRM-001", criticality="medium"
    )


@pytest.fixture
def access_request_pending(db, employee_user, system_erp):
    """Create a pending access request for testing"""
    from api.models import AccessRequest

    return AccessRequest.objects.create(
        requester=employee_user,
        system=system_erp,
        reason="Need access for testing",
        status="pending",
    )


@pytest.fixture
def access_request_approved(db, employee_user, system_crm, manager_user):
    """Create an approved access request for testing"""
    from api.models import AccessRequest

    request = AccessRequest.objects.create(
        requester=employee_user,
        system=system_crm,
        reason="Approved request",
        status="approved",
        acted_by=manager_user,
    )
    return request


@pytest.fixture
def access_request_rejected(db, employee_user, system_erp, admin_user):
    """Create a rejected access request for testing"""
    from api.models import AccessRequest

    request = AccessRequest.objects.create(
        requester=employee_user,
        system=system_erp,
        reason="Rejected request",
        status="rejected",
        acted_by=admin_user,
    )
    return request
