import pytest
from django.contrib.auth import get_user_model

from api.models import CustomUser
from api.services import UserService

User = get_user_model()


class TestUserService:
    """Test suite for UserService"""

    def test_get_user_by_id_existing_user(self, employee_user):
        """Test getting an existing user by ID"""
        user = UserService.get_user_by_id(employee_user.id)
        assert user is not None
        assert user.id == employee_user.id
        assert user.username == employee_user.username

    def test_get_user_by_id_nonexistent_user(self, db):
        """Test getting a non-existent user returns None"""
        user = UserService.get_user_by_id(99999)
        assert user is None

    def test_create_user(self, db):
        """Test creating a new user"""
        user = UserService.create_user(
            username="newuser",
            email="new@test.com",
            first_name="New",
            last_name="User",
            department="HR",
            role="employee",
            password="password123",
        )
        assert user is not None
        assert user.username == "newuser"
        assert user.email == "new@test.com"
        assert user.first_name == "New"
        assert user.last_name == "User"
        assert user.department == "HR"
        assert user.role == "employee"
        assert user.check_password("password123")

    def test_create_user_with_default_password(self, db):
        """Test creating a user with default password"""
        user = UserService.create_user(
            username="defaultuser",
            email="default@test.com",
            first_name="Default",
            last_name="User",
            department="IT",
            role="employee",
        )
        assert user.check_password("defaultpassword")

    def test_get_all_users(self, admin_user, manager_user, employee_user):
        """Test getting all users"""
        users = UserService.get_all_users()
        assert users.count() >= 3
        user_ids = [u.id for u in users]
        assert admin_user.id in user_ids
        assert manager_user.id in user_ids
        assert employee_user.id in user_ids

    def test_delete_user_existing(self, db):
        """Test deleting an existing user"""
        user = UserService.create_user(
            username="todelete",
            email="delete@test.com",
            first_name="To",
            last_name="Delete",
            department="IT",
            role="employee",
        )
        user_id = user.id
        result = UserService.delete_user(user_id)
        assert result is True
        assert UserService.get_user_by_id(user_id) is None

    def test_delete_user_nonexistent(self, db):
        """Test deleting a non-existent user returns False"""
        result = UserService.delete_user(99999)
        assert result is False

    def test_is_employee(self, employee_user):
        """Test checking if user is employee"""
        assert UserService.is_employee(employee_user) is True

    def test_is_employee_false(self, manager_user):
        """Test checking if non-employee returns False"""
        assert UserService.is_employee(manager_user) is False

    def test_is_manager(self, manager_user):
        """Test checking if user is manager"""
        assert UserService.is_manager(manager_user) is True

    def test_is_manager_false(self, employee_user):
        """Test checking if non-manager returns False"""
        assert UserService.is_manager(employee_user) is False

    def test_is_admin(self, admin_user):
        """Test checking if user is admin"""
        assert UserService.is_admin(admin_user) is True

    def test_is_admin_false(self, employee_user):
        """Test checking if non-admin returns False"""
        assert UserService.is_admin(employee_user) is False

    def test_all_role_checks(self, admin_user, manager_user, employee_user):
        """Test all role checks for each user type"""
        # Admin checks
        assert UserService.is_admin(admin_user) is True
        assert UserService.is_manager(admin_user) is False
        assert UserService.is_employee(admin_user) is False

        # Manager checks
        assert UserService.is_admin(manager_user) is False
        assert UserService.is_manager(manager_user) is True
        assert UserService.is_employee(manager_user) is False

        # Employee checks
        assert UserService.is_admin(employee_user) is False
        assert UserService.is_manager(employee_user) is False
        assert UserService.is_employee(employee_user) is True
