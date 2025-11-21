from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import AccessRequest, AccessRequestAuditLog, CustomUser, System


class CustomUserSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "department",
            "role",
            "name",
        ]
        read_only_fields = ["id"]

    def get_name(self, obj: CustomUser):
        return f"{obj.first_name} {obj.last_name}"


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom JWT serializer that adds user info to the token response
    """

    def validate(self, attrs):
        data = super().validate(attrs)

        # Add custom claims
        data["user_id"] = self.user.id
        data["username"] = self.user.username
        data["role"] = self.user.role
        data["department"] = self.user.department
        data["name"] = f"{self.user.first_name} {self.user.last_name}"

        return data


class SystemSerializer(serializers.ModelSerializer):
    class Meta:
        model = System
        fields = ["id", "name", "code", "criticality"]
        read_only_fields = ["id"]


class AccessRequestListSerializer(serializers.ModelSerializer):
    requester = CustomUserSerializer(read_only=True)
    system = SystemSerializer(read_only=True)
    acted_by = CustomUserSerializer(read_only=True)

    class Meta:
        model = AccessRequest
        fields = [
            "id",
            "requester",
            "system",
            "reason",
            "status",
            "acted_by",
            "acted_at",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "requester",
            "status",
            "acted_by",
            "acted_at",
            "created_at",
        ]


class AccessRequestCreateSerializer(serializers.ModelSerializer):
    system_id = serializers.IntegerField(write_only=True)
    user_requester = CustomUserSerializer(read_only=True, source="requester")

    class Meta:
        model = AccessRequest
        fields = ["id", "system_id", "reason", "requester", "user_requester"]
        extra_kwargs = {"requester": {"required": False}}
        read_only_fields = ["id"]

    def validate_system_id(self, value: int):
        try:
            System.objects.get(id=value)
        except System.DoesNotExist:
            raise serializers.ValidationError("System does not exist.")
        return value

    def create(self, validated_data: dict):
        system_id = validated_data.pop("system_id")
        system = System.objects.get(id=system_id)
        access_request = AccessRequest.objects.create(system=system, **validated_data)
        return access_request


class AccessRequestAuditLogSerializer(serializers.ModelSerializer):
    performed_by = CustomUserSerializer(read_only=True)

    class Meta:
        model = AccessRequestAuditLog
        fields = [
            "id",
            "request",
            "performed_by",
            "old_status",
            "new_status",
            "timestamp",
        ]
        read_only_fields = [
            "id",
            "request",
            "performed_by",
            "old_status",
            "new_status",
            "timestamp",
        ]
