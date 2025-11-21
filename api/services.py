from django.db.models import QuerySet
from django.utils import timezone

from api.models import AccessRequest, AccessRequestAuditLog, CustomUser, System


class UserService:
    @staticmethod
    def get_user_by_id(user_id: int):
        try:
            return CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            return None

    @staticmethod
    def create_user(
        username: str,
        email: str,
        first_name: str,
        last_name: str,
        department: str,
        role: str,
        password: str = "defaultpassword",
    ):
        user = CustomUser(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            department=department,
            role=role,
        )
        user.set_password(password)
        user.save()
        return user

    @staticmethod
    def get_all_users():
        return CustomUser.objects.all()

    @staticmethod
    def delete_user(user_id: int):
        user = UserService.get_user_by_id(user_id)
        if user:
            user.delete()
            return True
        return False

    @staticmethod
    def is_employee(user: CustomUser):
        return user.role == CustomUser.EMPLOYEE

    @staticmethod
    def is_manager(user: CustomUser):
        return user.role == CustomUser.MANAGER

    @staticmethod
    def is_admin(user: CustomUser):
        return user.role == CustomUser.ADMIN


class AccessRequestService:
    @staticmethod
    def get_request_by_id(request_id: int) -> AccessRequest | None:
        try:
            return AccessRequest.objects.get(id=request_id)
        except AccessRequest.DoesNotExist:
            return None

    @staticmethod
    def create_request(
        requester: CustomUser, system: System, reason: str
    ) -> AccessRequest:
        access_request: AccessRequest = AccessRequest(
            requester=requester, system=system, reason=reason
        )
        access_request.save()
        return access_request

    @staticmethod
    def get_all_requests() -> QuerySet:
        return AccessRequest.objects.all()

    @staticmethod
    def get_requests(user: CustomUser) -> QuerySet:
        if UserService.is_admin(user):
            return AccessRequest.objects.all()
        elif UserService.is_manager(user):
            return AccessRequestService.get_requests_by_department(user.department)
        else:
            return AccessRequestService.get_requests_by_requester(user)

    @staticmethod
    def get_requests_by_requester(requester: CustomUser) -> QuerySet:
        return AccessRequest.objects.filter(requester=requester)

    @staticmethod
    def get_requests_by_department(department: str) -> QuerySet:
        return AccessRequest.objects.select_related("requester").filter(
            requester__department=department
        )

    @staticmethod
    def approve_request(request_id: int, acted_by: CustomUser) -> AccessRequest | None:
        access_request: AccessRequest = AccessRequestService.get_request_by_id(
            request_id
        )
        if (
            access_request
            and access_request.status == AccessRequest.PENDING
            and AccessRequestService.can_user_approve(access_request, acted_by)
        ):
            old_status = access_request.status
            access_request.status = AccessRequest.APPROVED
            access_request.acted_by = acted_by
            access_request.acted_at = timezone.now()
            access_request.save()

            # Create audit log
            AccessRequestService._create_audit_log(
                request=access_request,
                performed_by=acted_by,
                old_status=old_status,
                new_status=AccessRequest.APPROVED,
            )

            return access_request
        return None

    @staticmethod
    def reject_request(request_id: int, acted_by: CustomUser) -> AccessRequest | None:
        access_request: AccessRequest | None = AccessRequestService.get_request_by_id(
            request_id
        )
        if (
            access_request
            and access_request.status == AccessRequest.PENDING
            and AccessRequestService.can_user_approve(access_request, acted_by)
        ):
            old_status = access_request.status
            access_request.status = AccessRequest.REJECTED
            access_request.acted_by = acted_by
            access_request.acted_at = timezone.now()
            access_request.save()

            # Create audit log
            AccessRequestService._create_audit_log(
                request=access_request,
                performed_by=acted_by,
                old_status=old_status,
                new_status=AccessRequest.REJECTED,
            )

            return access_request
        return None

    @staticmethod
    def _create_audit_log(
        request: AccessRequest,
        performed_by: CustomUser,
        old_status: str,
        new_status: str,
    ) -> bool:
        """
        Create an audit log entry for status changes
        """
        AccessRequestAuditLog.objects.create(
            request=request,
            performed_by=performed_by,
            old_status=old_status,
            new_status=new_status,
        )
        return True

    @staticmethod
    def can_user_approve(access_request: AccessRequest, user: CustomUser) -> bool:
        return UserService.is_admin(user) or (
            UserService.is_manager(user)
            and access_request.requester.department == user.department
        )
