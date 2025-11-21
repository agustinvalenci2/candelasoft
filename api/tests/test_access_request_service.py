import pytest
from django.utils import timezone

from api.models import AccessRequest, AccessRequestAuditLog
from api.services import AccessRequestService, UserService


class TestAccessRequestService:
    """Test suite for AccessRequestService"""

    def test_get_request_by_id_existing(self, access_request_pending):
        """Test getting an existing request by ID"""
        request = AccessRequestService.get_request_by_id(access_request_pending.id)
        assert request is not None
        assert request.id == access_request_pending.id
        assert request.status == "pending"

    def test_get_request_by_id_nonexistent(self, db):
        """Test getting a non-existent request returns None"""
        request = AccessRequestService.get_request_by_id(99999)
        assert request is None

    def test_create_request(self, employee_user, system_erp):
        """Test creating a new access request"""
        request = AccessRequestService.create_request(
            requester=employee_user, system=system_erp, reason="Need access for project"
        )
        assert request is not None
        assert request.requester == employee_user
        assert request.system == system_erp
        assert request.reason == "Need access for project"
        assert request.status == "pending"
        assert request.acted_by is None
        assert request.acted_at is None

    def test_get_all_requests(self, access_request_pending, access_request_approved):
        """Test getting all access requests"""
        requests = AccessRequestService.get_all_requests()
        assert requests.count() >= 2
        request_ids = [r.id for r in requests]
        assert access_request_pending.id in request_ids
        assert access_request_approved.id in request_ids

    def test_get_requests_as_admin(
        self, admin_user, access_request_pending, access_request_approved
    ):
        """Test admin can see all requests"""
        requests = AccessRequestService.get_requests(admin_user)
        assert requests.count() >= 2
        request_ids = [r.id for r in requests]
        assert access_request_pending.id in request_ids
        assert access_request_approved.id in request_ids

    def test_get_requests_as_manager_same_department(
        self, manager_user, employee_user, system_erp, db
    ):
        """Test manager can see requests from their department"""
        # Both manager and employee are in IT department
        request = AccessRequest.objects.create(
            requester=employee_user,
            system=system_erp,
            reason="Department test",
            status="pending",
        )
        requests = AccessRequestService.get_requests(manager_user)
        request_ids = [r.id for r in requests]
        assert request.id in request_ids

    def test_get_requests_as_manager_different_department(
        self, manager_user, employee_user_sales, system_erp, db
    ):
        """Test manager cannot see requests from other departments"""
        # Manager is IT, employee_user_sales is Sales
        request = AccessRequest.objects.create(
            requester=employee_user_sales,
            system=system_erp,
            reason="Other department test",
            status="pending",
        )
        requests = AccessRequestService.get_requests(manager_user)
        request_ids = [r.id for r in requests]
        assert request.id not in request_ids

    def test_get_requests_as_employee(
        self, employee_user, employee_user_sales, system_erp, db
    ):
        """Test employee can only see their own requests"""
        # Create request for employee_user
        request1 = AccessRequest.objects.create(
            requester=employee_user,
            system=system_erp,
            reason="My request",
            status="pending",
        )
        # Create request for another employee
        request2 = AccessRequest.objects.create(
            requester=employee_user_sales,
            system=system_erp,
            reason="Other employee request",
            status="pending",
        )
        requests = AccessRequestService.get_requests(employee_user)
        request_ids = [r.id for r in requests]
        assert request1.id in request_ids
        assert request2.id not in request_ids

    def test_get_requests_by_requester(
        self, employee_user, employee_user_sales, system_erp, db
    ):
        """Test filtering requests by requester"""
        request1 = AccessRequest.objects.create(
            requester=employee_user,
            system=system_erp,
            reason="Request 1",
            status="pending",
        )
        request2 = AccessRequest.objects.create(
            requester=employee_user_sales,
            system=system_erp,
            reason="Request 2",
            status="pending",
        )

        requests = AccessRequestService.get_requests_by_requester(employee_user)
        request_ids = [r.id for r in requests]
        assert request1.id in request_ids
        assert request2.id not in request_ids

    def test_get_requests_by_department(
        self, employee_user, employee_user_sales, system_erp, db
    ):
        """Test filtering requests by department"""
        request_it = AccessRequest.objects.create(
            requester=employee_user,  # IT department
            system=system_erp,
            reason="IT request",
            status="pending",
        )
        request_sales = AccessRequest.objects.create(
            requester=employee_user_sales,  # Sales department
            system=system_erp,
            reason="Sales request",
            status="pending",
        )

        it_requests = AccessRequestService.get_requests_by_department("IT")
        it_request_ids = [r.id for r in it_requests]
        assert request_it.id in it_request_ids
        assert request_sales.id not in it_request_ids

    def test_approve_request_as_admin(self, admin_user, access_request_pending):
        """Test admin can approve any request"""
        initial_status = access_request_pending.status
        result = AccessRequestService.approve_request(
            access_request_pending.id, admin_user
        )

        assert result is not None
        assert result.status == "approved"
        assert result.acted_by == admin_user
        assert result.acted_at is not None

        # Check audit log was created
        audit_logs = AccessRequestAuditLog.objects.filter(request=result)
        assert audit_logs.count() == 1
        audit_log = audit_logs.first()
        assert audit_log.performed_by == admin_user
        assert audit_log.old_status == initial_status
        assert audit_log.new_status == "approved"

    def test_approve_request_as_manager_same_department(
        self, manager_user, employee_user, system_erp, db
    ):
        """Test manager can approve requests from their department"""
        request = AccessRequest.objects.create(
            requester=employee_user,  # Same IT department as manager
            system=system_erp,
            reason="Department approval test",
            status="pending",
        )

        result = AccessRequestService.approve_request(request.id, manager_user)
        assert result is not None
        assert result.status == "approved"
        assert result.acted_by == manager_user

    def test_approve_request_as_manager_different_department(
        self, manager_user, employee_user_sales, system_erp, db
    ):
        """Test manager cannot approve requests from other departments"""
        request = AccessRequest.objects.create(
            requester=employee_user_sales,  # Sales department
            system=system_erp,
            reason="Cross-department test",
            status="pending",
        )

        result = AccessRequestService.approve_request(request.id, manager_user)
        assert result is None

        # Verify request status unchanged
        request.refresh_from_db()
        assert request.status == "pending"

    def test_approve_request_as_employee(self, employee_user, access_request_pending):
        """Test employee cannot approve requests"""
        result = AccessRequestService.approve_request(
            access_request_pending.id, employee_user
        )
        assert result is None

        # Verify request status unchanged
        access_request_pending.refresh_from_db()
        assert access_request_pending.status == "pending"

    def test_approve_already_approved_request(
        self, admin_user, access_request_approved
    ):
        """Test cannot approve an already approved request"""
        result = AccessRequestService.approve_request(
            access_request_approved.id, admin_user
        )
        assert result is None

    def test_approve_rejected_request(self, admin_user, access_request_rejected):
        """Test cannot approve a rejected request"""
        result = AccessRequestService.approve_request(
            access_request_rejected.id, admin_user
        )
        assert result is None

    def test_reject_request_as_admin(self, admin_user, access_request_pending):
        """Test admin can reject any request"""
        initial_status = access_request_pending.status
        result = AccessRequestService.reject_request(
            access_request_pending.id, admin_user
        )

        assert result is not None
        assert result.status == "rejected"
        assert result.acted_by == admin_user
        assert result.acted_at is not None

        # Check audit log was created
        audit_logs = AccessRequestAuditLog.objects.filter(request=result)
        assert audit_logs.count() == 1
        audit_log = audit_logs.first()
        assert audit_log.performed_by == admin_user
        assert audit_log.old_status == initial_status
        assert audit_log.new_status == "rejected"

    def test_reject_request_as_manager_same_department(
        self, manager_user, employee_user, system_erp, db
    ):
        """Test manager can reject requests from their department"""
        request = AccessRequest.objects.create(
            requester=employee_user,
            system=system_erp,
            reason="Rejection test",
            status="pending",
        )

        result = AccessRequestService.reject_request(request.id, manager_user)
        assert result is not None
        assert result.status == "rejected"
        assert result.acted_by == manager_user

    def test_reject_request_as_manager_different_department(
        self, manager_user, employee_user_sales, system_erp, db
    ):
        """Test manager cannot reject requests from other departments"""
        request = AccessRequest.objects.create(
            requester=employee_user_sales,
            system=system_erp,
            reason="Cross-department rejection test",
            status="pending",
        )

        result = AccessRequestService.reject_request(request.id, manager_user)
        assert result is None

    def test_reject_request_as_employee(self, employee_user, access_request_pending):
        """Test employee cannot reject requests"""
        result = AccessRequestService.reject_request(
            access_request_pending.id, employee_user
        )
        assert result is None

    def test_reject_already_approved_request(self, admin_user, access_request_approved):
        """Test cannot reject an already approved request"""
        result = AccessRequestService.reject_request(
            access_request_approved.id, admin_user
        )
        assert result is None

    def test_reject_already_rejected_request(self, admin_user, access_request_rejected):
        """Test cannot reject an already rejected request"""
        result = AccessRequestService.reject_request(
            access_request_rejected.id, admin_user
        )
        assert result is None

    def test_can_user_approve_admin(self, admin_user, access_request_pending):
        """Test admin can approve any request"""
        result = AccessRequestService.can_user_approve(
            access_request_pending, admin_user
        )
        assert result is True

    def test_can_user_approve_manager_same_department(
        self, manager_user, employee_user, system_erp, db
    ):
        """Test manager can approve requests from their department"""
        request = AccessRequest.objects.create(
            requester=employee_user,
            system=system_erp,
            reason="Approval permission test",
            status="pending",
        )
        result = AccessRequestService.can_user_approve(request, manager_user)
        assert result is True

    def test_can_user_approve_manager_different_department(
        self, manager_user, employee_user_sales, system_erp, db
    ):
        """Test manager cannot approve requests from other departments"""
        request = AccessRequest.objects.create(
            requester=employee_user_sales,
            system=system_erp,
            reason="Cross-department permission test",
            status="pending",
        )
        result = AccessRequestService.can_user_approve(request, manager_user)
        assert result is False

    def test_can_user_approve_employee(self, employee_user, access_request_pending):
        """Test employee cannot approve requests"""
        result = AccessRequestService.can_user_approve(
            access_request_pending, employee_user
        )
        assert result is False

    def test_audit_log_creation(self, admin_user, access_request_pending):
        """Test that audit logs are properly created"""
        # Approve the request
        AccessRequestService.approve_request(access_request_pending.id, admin_user)

        # Check audit log
        audit_logs = AccessRequestAuditLog.objects.filter(
            request=access_request_pending
        )
        assert audit_logs.count() == 1

        audit_log = audit_logs.first()
        assert audit_log.request == access_request_pending
        assert audit_log.performed_by == admin_user
        assert audit_log.old_status == "pending"
        assert audit_log.new_status == "approved"
        assert audit_log.timestamp is not None

    def test_multiple_status_changes_create_multiple_audit_logs(
        self, admin_user, employee_user, system_erp, db
    ):
        """Test that multiple status changes create separate audit logs"""
        # Create a pending request
        request = AccessRequest.objects.create(
            requester=employee_user,
            system=system_erp,
            reason="Multiple changes test",
            status="pending",
        )

        # Approve it
        AccessRequestService.approve_request(request.id, admin_user)

        # Create another pending request to reject
        request2 = AccessRequest.objects.create(
            requester=employee_user,
            system=system_erp,
            reason="Rejection test",
            status="pending",
        )

        # Reject it
        AccessRequestService.reject_request(request2.id, admin_user)

        # Check we have 2 audit logs total
        audit_logs = AccessRequestAuditLog.objects.filter(performed_by=admin_user)
        assert audit_logs.count() == 2
