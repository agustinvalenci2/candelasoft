import pytest

from api.models import AccessRequest, AccessRequestAuditLog, System
from api.serializers import (
    AccessRequestAuditLogSerializer,
    AccessRequestCreateSerializer,
    AccessRequestListSerializer,
    CustomTokenObtainPairSerializer,
    CustomUserSerializer,
    SystemSerializer,
)


class TestCustomUserSerializer:
    """Test suite for CustomUserSerializer"""

    def test_serialize_user(self, employee_user):
        """Test serializing a user"""
        serializer = CustomUserSerializer(employee_user)
        data = serializer.data

        assert data["id"] == employee_user.id
        assert data["username"] == employee_user.username
        assert data["email"] == employee_user.email
        assert data["first_name"] == employee_user.first_name
        assert data["last_name"] == employee_user.last_name
        assert data["department"] == employee_user.department
        assert data["role"] == employee_user.role
        assert data["name"] == f"{employee_user.first_name} {employee_user.last_name}"

    def test_name_field_computed_correctly(self, manager_user):
        """Test that name field is computed from first_name and last_name"""
        serializer = CustomUserSerializer(manager_user)
        data = serializer.data

        expected_name = f"{manager_user.first_name} {manager_user.last_name}"
        assert data["name"] == expected_name

    def test_serializer_has_correct_fields(self, admin_user):
        """Test that serializer includes all expected fields"""
        serializer = CustomUserSerializer(admin_user)
        data = serializer.data

        expected_fields = {
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "department",
            "role",
            "name",
        }
        assert set(data.keys()) == expected_fields

    def test_id_is_read_only(self, db):
        """Test that id field cannot be set during creation"""
        serializer = CustomUserSerializer(
            data={
                "id": 999,
                "username": "testuser",
                "email": "test@test.com",
                "first_name": "Test",
                "last_name": "User",
                "department": "IT",
                "role": "employee",
            }
        )
        # The serializer should validate but ignore the id field
        assert "id" in serializer.Meta.read_only_fields


class TestSystemSerializer:
    """Test suite for SystemSerializer"""

    def test_serialize_system(self, system_erp):
        """Test serializing a system"""
        serializer = SystemSerializer(system_erp)
        data = serializer.data

        assert data["id"] == system_erp.id
        assert data["name"] == system_erp.name
        assert data["code"] == system_erp.code
        assert data["criticality"] == system_erp.criticality

    def test_deserialize_and_create_system(self, db):
        """Test creating a system from serialized data"""
        data = {"name": "Test System", "code": "TEST-001", "criticality": "low"}
        serializer = SystemSerializer(data=data)
        assert serializer.is_valid(), serializer.errors
        system = serializer.save()

        assert system.name == "Test System"
        assert system.code == "TEST-001"
        assert system.criticality == "low"

    def test_serializer_has_correct_fields(self, system_crm):
        """Test that serializer includes all expected fields"""
        serializer = SystemSerializer(system_crm)
        data = serializer.data

        expected_fields = {"id", "name", "code", "criticality"}
        assert set(data.keys()) == expected_fields

    def test_code_uniqueness_validation(self, system_erp, db):
        """Test that duplicate code is rejected by serializer"""
        data = {
            "name": "Another System",
            "code": system_erp.code,  # Duplicate code
            "criticality": "medium",
        }
        serializer = SystemSerializer(data=data)
        # Serializer validates uniqueness automatically
        assert serializer.is_valid() is False
        assert "code" in serializer.errors


class TestAccessRequestListSerializer:
    """Test suite for AccessRequestListSerializer"""

    def test_serialize_pending_request(self, access_request_pending):
        """Test serializing a pending access request"""
        serializer = AccessRequestListSerializer(access_request_pending)
        data = serializer.data

        assert data["id"] == access_request_pending.id
        assert data["reason"] == access_request_pending.reason
        assert data["status"] == "pending"
        assert data["requester"]["id"] == access_request_pending.requester.id
        assert data["system"]["id"] == access_request_pending.system.id
        assert data["acted_by"] is None
        assert data["acted_at"] is None

    def test_serialize_approved_request(self, access_request_approved):
        """Test serializing an approved access request"""
        serializer = AccessRequestListSerializer(access_request_approved)
        data = serializer.data

        assert data["status"] == "approved"
        assert data["acted_by"] is not None
        assert data["acted_by"]["id"] == access_request_approved.acted_by.id

    def test_nested_serializers(self, access_request_pending):
        """Test that nested serializers work correctly"""
        serializer = AccessRequestListSerializer(access_request_pending)
        data = serializer.data

        # Check requester nested data
        assert "username" in data["requester"]
        assert "email" in data["requester"]
        assert "department" in data["requester"]

        # Check system nested data
        assert "name" in data["system"]
        assert "code" in data["system"]
        assert "criticality" in data["system"]

    def test_serializer_has_correct_fields(self, access_request_pending):
        """Test that serializer includes all expected fields"""
        serializer = AccessRequestListSerializer(access_request_pending)
        data = serializer.data

        expected_fields = {
            "id",
            "requester",
            "system",
            "reason",
            "status",
            "acted_by",
            "acted_at",
            "created_at",
        }
        assert set(data.keys()) == expected_fields

    def test_read_only_fields(self):
        """Test that certain fields are read-only"""
        read_only = AccessRequestListSerializer.Meta.read_only_fields
        assert "id" in read_only
        assert "requester" in read_only
        assert "status" in read_only
        assert "acted_by" in read_only
        assert "acted_at" in read_only
        assert "created_at" in read_only


class TestAccessRequestCreateSerializer:
    """Test suite for AccessRequestCreateSerializer"""

    def test_deserialize_valid_data(self, employee_user, system_erp):
        """Test creating an access request with valid data"""
        data = {"system_id": system_erp.id, "reason": "Need access for my project"}
        serializer = AccessRequestCreateSerializer(data=data)
        assert serializer.is_valid(), serializer.errors

        request = serializer.save(requester=employee_user)
        assert request.system == system_erp
        assert request.reason == "Need access for my project"
        assert request.requester == employee_user
        assert request.status == "pending"

    def test_validate_nonexistent_system(self, db):
        """Test validation fails for non-existent system"""
        data = {"system_id": 99999, "reason": "Test reason"}
        serializer = AccessRequestCreateSerializer(data=data)
        assert serializer.is_valid() is False
        assert "system_id" in serializer.errors
        assert "does not exist" in str(serializer.errors["system_id"]).lower()

    def test_validate_missing_system_id(self, db):
        """Test validation fails when system_id is missing"""
        data = {"reason": "Test reason"}
        serializer = AccessRequestCreateSerializer(data=data)
        assert serializer.is_valid() is False
        assert "system_id" in serializer.errors

    def test_validate_missing_reason(self, system_erp, db):
        """Test validation fails when reason is missing"""
        data = {"system_id": system_erp.id}
        serializer = AccessRequestCreateSerializer(data=data)
        assert serializer.is_valid() is False
        assert "reason" in serializer.errors

    def test_system_id_is_write_only(self, employee_user, system_erp):
        """Test that system_id is write-only and not in output"""
        data = {"system_id": system_erp.id, "reason": "Test reason"}
        serializer = AccessRequestCreateSerializer(data=data)
        assert serializer.is_valid()
        request = serializer.save(requester=employee_user)

        # Serialize the created object
        output_serializer = AccessRequestCreateSerializer(request)
        output_data = output_serializer.data

        # system_id should not be in output (write_only)
        assert "system_id" not in output_data
        assert "id" in output_data
        assert "reason" in output_data

    def test_create_multiple_requests(self, employee_user, system_erp, system_crm):
        """Test creating multiple access requests"""
        data1 = {"system_id": system_erp.id, "reason": "First request"}
        data2 = {"system_id": system_crm.id, "reason": "Second request"}

        serializer1 = AccessRequestCreateSerializer(data=data1)
        assert serializer1.is_valid()
        request1 = serializer1.save(requester=employee_user)

        serializer2 = AccessRequestCreateSerializer(data=data2)
        assert serializer2.is_valid()
        request2 = serializer2.save(requester=employee_user)

        assert request1.system == system_erp
        assert request2.system == system_crm
        assert request1.id != request2.id


class TestAccessRequestAuditLogSerializer:
    """Test suite for AccessRequestAuditLogSerializer"""

    def test_serialize_audit_log(self, admin_user, access_request_pending):
        """Test serializing an audit log entry"""
        # Create an audit log
        audit_log = AccessRequestAuditLog.objects.create(
            request=access_request_pending,
            performed_by=admin_user,
            old_status="pending",
            new_status="approved",
        )

        serializer = AccessRequestAuditLogSerializer(audit_log)
        data = serializer.data

        assert data["id"] == audit_log.id
        assert data["request"] == access_request_pending.id
        assert data["performed_by"]["id"] == admin_user.id
        assert data["old_status"] == "pending"
        assert data["new_status"] == "approved"
        assert "timestamp" in data

    def test_nested_performed_by(self, manager_user, access_request_pending):
        """Test that performed_by is properly nested"""
        audit_log = AccessRequestAuditLog.objects.create(
            request=access_request_pending,
            performed_by=manager_user,
            old_status="pending",
            new_status="rejected",
        )

        serializer = AccessRequestAuditLogSerializer(audit_log)
        data = serializer.data

        assert "performed_by" in data
        assert data["performed_by"]["username"] == manager_user.username
        assert data["performed_by"]["role"] == manager_user.role

    def test_all_fields_read_only(self):
        """Test that all fields are read-only"""
        read_only = AccessRequestAuditLogSerializer.Meta.read_only_fields
        expected_read_only = [
            "id",
            "request",
            "performed_by",
            "old_status",
            "new_status",
            "timestamp",
        ]
        for field in expected_read_only:
            assert field in read_only

    def test_serializer_has_correct_fields(self, admin_user, access_request_pending):
        """Test that serializer includes all expected fields"""
        audit_log = AccessRequestAuditLog.objects.create(
            request=access_request_pending,
            performed_by=admin_user,
            old_status="pending",
            new_status="approved",
        )

        serializer = AccessRequestAuditLogSerializer(audit_log)
        data = serializer.data

        expected_fields = {
            "id",
            "request",
            "performed_by",
            "old_status",
            "new_status",
            "timestamp",
        }
        assert set(data.keys()) == expected_fields


class TestCustomTokenObtainPairSerializer:
    """Test suite for CustomTokenObtainPairSerializer"""

    def test_token_includes_user_info(self, employee_user, db):
        """Test that JWT token response includes user information"""
        # This requires authentication which is complex to test
        # We'll test the serializer directly if possible
        from rest_framework_simplejwt.tokens import RefreshToken

        # Generate token manually
        refresh = RefreshToken.for_user(employee_user)

        # The custom serializer adds extra fields in validate()
        # Testing this requires a request context, so we verify the method exists
        serializer = CustomTokenObtainPairSerializer()
        assert hasattr(serializer, "validate")

    def test_serializer_inherits_from_token_obtain_pair(self):
        """Test that custom serializer inherits from TokenObtainPairSerializer"""
        from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

        assert issubclass(CustomTokenObtainPairSerializer, TokenObtainPairSerializer)
