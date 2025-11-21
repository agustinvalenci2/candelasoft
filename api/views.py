from django.contrib.auth.models import AbstractUser
from django.db.models import QuerySet
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.pagination import PageNumberPagination
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import AccessRequest, CustomUser, System
from .serializers import (
    AccessRequestCreateSerializer,
    AccessRequestListSerializer,
    CustomTokenObtainPairSerializer,
    CustomUserSerializer,
    SystemSerializer,
)
from .services import AccessRequestService, UserService

# ==================== Authentication Views ====================


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    POST /auth/login/ → returns JWT access and refresh tokens with user info
    """

    serializer_class = CustomTokenObtainPairSerializer


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def me_view(request: Request) -> Response:
    """
    GET /auth/me/ → info of authenticated user
    """
    if not request.user.is_authenticated:
        return Response(
            {"error": "Authentication required"}, status=status.HTTP_403_FORBIDDEN
        )

    serializer = CustomUserSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)


# ==================== System Views ====================


class SystemListCreateView(generics.ListCreateAPIView):
    """
    GET /systems/ → list systems
    POST /systems/ → create system (only ADMIN)
    """

    queryset = System.objects.all()
    serializer_class = SystemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self) -> list[permissions.BasePermission]:
        if self.request.method == "POST":
            return [permissions.IsAuthenticated(), IsAdminUser()]
        return [permissions.IsAuthenticated()]


# ==================== Access Request Views ====================


class AccessRequestPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class AccessRequestListCreateView(generics.ListCreateAPIView):
    """
    GET /access-requests/ → list with filters and pagination
    POST /access-requests/ → create (EMPLOYEE, MANAGER, ADMIN)
    """

    permission_classes: list[permissions.BasePermission] = [permissions.IsAuthenticated]
    pagination_class: type[PageNumberPagination] = AccessRequestPagination

    def get_queryset(self) -> QuerySet:
        user: AbstractUser = self.request.user
        queryset: QuerySet = AccessRequestService.get_requests(user)
        status_filter: str | None = self.request.query_params.get("status", None)
        system_id_filter: int | None = self.request.query_params.get("system_id", None)

        if status_filter:
            queryset = queryset.filter(status=status_filter)

        if system_id_filter:
            queryset = queryset.filter(system_id=system_id_filter)

        return queryset.select_related("requester", "system", "acted_by")

    def get_serializer_class(self):
        if self.request.method == "POST":
            return AccessRequestCreateSerializer
        return AccessRequestListSerializer

    def perform_create(self, serializer):
        print(serializer.validated_data)
        if not serializer.validated_data.get("requester"):
            serializer.save(requester=self.request.user)
        else:
            serializer.save()


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def approve_access_request(request, pk):
    """
    POST /access-requests/{id}/approve/ → approve request
    """
    access_request: AccessRequest | None = AccessRequestService.approve_request(
        pk, request.user
    )

    if access_request:
        serializer: AccessRequestListSerializer = AccessRequestListSerializer(
            access_request
        )
        return Response(serializer.data, status=status.HTTP_200_OK)

    return Response(
        {
            "error": "Unable to approve request. It may not exist, not be pending, or you lack permission."
        },
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def reject_access_request(request, pk: int) -> Response:
    """
    POST /access-requests/{id}/reject/ → reject request
    """
    access_request: AccessRequest | None = AccessRequestService.reject_request(
        pk, request.user
    )

    if access_request:
        serializer: AccessRequestListSerializer = AccessRequestListSerializer(
            access_request
        )
        return Response(serializer.data, status=status.HTTP_200_OK)

    return Response(
        {
            "error": "Unable to reject request. It may not exist, not be pending, or you lack permission."
        },
        status=status.HTTP_400_BAD_REQUEST,
    )


# ==================== Custom Permissions ====================


class IsAdminUser(permissions.BasePermission):
    """
    Custom permission to only allow admin users
    """

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and UserService.is_admin(request.user)
        )
