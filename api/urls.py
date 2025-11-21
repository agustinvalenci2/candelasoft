from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    AccessRequestListCreateView,
    CustomTokenObtainPairView,
    SystemListCreateView,
    approve_access_request,
    me_view,
    reject_access_request,
)

urlpatterns = [
    # Authentication - JWT
    path("auth/login/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/me/", me_view, name="me"),
    # Systems
    path("systems/", SystemListCreateView.as_view(), name="system-list-create"),
    # Access Requests
    path(
        "access-requests/",
        AccessRequestListCreateView.as_view(),
        name="access-request-list-create",
    ),
    path(
        "access-requests/<int:pk>/approve/",
        approve_access_request,
        name="access-request-approve",
    ),
    path(
        "access-requests/<int:pk>/reject/",
        reject_access_request,
        name="access-request-reject",
    ),
]
