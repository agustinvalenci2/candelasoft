from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    EMPLOYEE = "employee"
    MANAGER = "manager"
    ADMIN = "admin"

    ROLE_CHOICES = [
        (EMPLOYEE, "Employee"),
        (MANAGER, "Manager"),
        (ADMIN, "Admin"),
    ]
    id = models.AutoField(primary_key=True)
    department = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=EMPLOYEE)

    class Meta:
        verbose_name = "Custom User"
        verbose_name_plural = "Custom Users"
        indexes = [
            models.Index(fields=["department"]),
        ]


class System(models.Model):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICALITY_CHOICES = [
        (LOW, "Low"),
        (MEDIUM, "Medium"),
        (HIGH, "High"),
    ]
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    criticality = models.CharField(
        max_length=20, choices=CRITICALITY_CHOICES, default=LOW
    )


class AccessRequest(models.Model):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (APPROVED, "Approved"),
        (REJECTED, "Rejected"),
    ]
    id = models.AutoField(primary_key=True)
    requester = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    system = models.ForeignKey(System, on_delete=models.CASCADE)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    acted_by = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="acted_requests",
    )
    acted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["system"]),
        ]


class AccessRequestAuditLog(models.Model):
    id = models.AutoField(primary_key=True)
    request = models.ForeignKey(
        AccessRequest, on_delete=models.CASCADE, related_name="audit_logs"
    )
    performed_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    old_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]
