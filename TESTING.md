# Testing Guide

## Setup

1. Install test dependencies:
```bash
pip install -r requirements.txt
```

## Running Tests

### Run all tests:
```bash
pytest
```

### Run with coverage:
```bash
pytest --cov=api --cov-report=html
```

### Run specific test files:
```bash
# Test services only
pytest api/tests/test_user_service.py
pytest api/tests/test_access_request_service.py

# Test serializers only
pytest api/tests/test_serializers.py
```

### Run specific test classes:
```bash
pytest api/tests/test_user_service.py::TestUserService
pytest api/tests/test_serializers.py::TestSystemSerializer
```

### Run specific test methods:
```bash
pytest api/tests/test_user_service.py::TestUserService::test_create_user
```

### Run with verbose output:
```bash
pytest -v
```

### Run and stop at first failure:
```bash
pytest -x
```

### Run tests matching a pattern:
```bash
pytest -k "approve"  # Runs all tests with "approve" in the name
pytest -k "admin"    # Runs all tests with "admin" in the name
```

## Test Structure

```
api/tests/
├── __init__.py
├── conftest.py                      # Pytest fixtures
├── test_user_service.py             # UserService tests
├── test_access_request_service.py   # AccessRequestService tests
└── test_serializers.py              # All serializer tests
```

## Test Coverage

The test suite covers:

### UserService (test_user_service.py)
- ✅ get_user_by_id (existing and non-existent)
- ✅ create_user (with custom and default password)
- ✅ get_all_users
- ✅ delete_user (existing and non-existent)
- ✅ is_employee, is_manager, is_admin
- ✅ Role checks for all user types

### AccessRequestService (test_access_request_service.py)
- ✅ get_request_by_id (existing and non-existent)
- ✅ create_request
- ✅ get_all_requests
- ✅ get_requests (with role-based filtering)
- ✅ get_requests_by_requester
- ✅ get_requests_by_department
- ✅ approve_request (admin, manager same/different dept, employee)
- ✅ reject_request (admin, manager same/different dept, employee)
- ✅ can_user_approve (all permission combinations)
- ✅ Audit log creation on approve/reject
- ✅ Cannot approve/reject already processed requests

### Serializers (test_serializers.py)
- ✅ CustomUserSerializer (serialization, name field computation)
- ✅ SystemSerializer (serialization, deserialization, creation)
- ✅ AccessRequestListSerializer (pending/approved, nested serializers)
- ✅ AccessRequestCreateSerializer (validation, system_id validation)
- ✅ AccessRequestAuditLogSerializer (serialization, nested data)
- ✅ CustomTokenObtainPairSerializer (inheritance verification)

## Fixtures

Common fixtures available in all tests (defined in conftest.py):

- `admin_user` - Admin user in IT department
- `manager_user` - Manager user in IT department
- `employee_user` - Employee user in IT department
- `employee_user_sales` - Employee user in Sales department
- `system_erp` - ERP System (high criticality)
- `system_crm` - CRM System (medium criticality)
- `access_request_pending` - Pending access request
- `access_request_approved` - Approved access request
- `access_request_rejected` - Rejected access request

## Writing New Tests

Example:
```python
import pytest
from api.services import UserService

class TestNewFeature:
    def test_something(self, employee_user, system_erp):
        """Test description"""
        # Arrange
        # ...

        # Act
        result = UserService.some_method(employee_user)

        # Assert
        assert result is not None
```

## Continuous Integration

To integrate with CI/CD pipelines:
```bash
# Run tests with JUnit XML output
pytest --junitxml=test-results.xml

# Run with coverage and generate XML report
pytest --cov=api --cov-report=xml --cov-report=term
```

## Troubleshooting

### Database issues:
```bash
# Create test database
python manage.py migrate

# Reuse database between test runs (faster)
pytest --reuse-db

# Force recreate test database
pytest --create-db
```

### Clear pytest cache:
```bash
pytest --cache-clear
```

## Test Statistics

- **Total Test Files**: 3
- **Total Test Classes**: 8
- **Total Test Methods**: 70+
- **Coverage**: Services and Serializers

Run `pytest --collect-only` to see all available tests.
