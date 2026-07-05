"""
Authentication Service
Handles user authentication and authorization
"""

import hashlib
import sys
sys.path.insert(0, '..')
from models.user import User
from models.employee import Employee
from database.database import db


class AuthService:
    """Service for authentication operations"""

    @staticmethod
    def hash_password(password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    @staticmethod
    def verify_password(password, password_hash):
        """Verify password against hash"""
        return AuthService.hash_password(password) == password_hash

    @staticmethod
    def authenticate(username, password):
        """Authenticate user by username and password"""
        if not username or not password:
            return None, "Username and password are required"

        user = User.get_by_username(username)
        if user is None:
            return None, "Invalid username or password"

        if AuthService.verify_password(password, user.password_hash):
            # Get employee details if exists
            employee = AuthService.get_employee_by_user_id(user.id)
            return user, "Login successful"
        else:
            return None, "Invalid username or password"

    @staticmethod
    def get_employee_by_user_id(user_id):
        """Get employee associated with user"""
        query = "SELECT * FROM employees WHERE user_id = ?"
        result = db.fetch_one(query, (user_id,))
        if result:
            return Employee(**dict(result))
        return None

    @staticmethod
    def create_user(username, email, password, role='Employee'):
        """Create a new user with hashed password"""
        # Validate inputs
        if not username or not email or not password:
            return None, "Username, email, and password are required"

        # Check for existing username
        if User.username_exists(username):
            return None, "Username already exists"

        # Check for existing email
        if User.email_exists(email):
            return None, "Email already exists"

        # Hash password
        password_hash = AuthService.hash_password(password)

        try:
            user_id = User.create(username, email, password_hash, role)
            return user_id, "User created successfully"
        except Exception as e:
            return None, f"Failed to create user: {str(e)}"

    @staticmethod
    def create_user_with_employee(username, email, password, role,
                                   employee_code, full_name, phone=None,
                                   department=None, designation=None):
        """Create user and associated employee record"""
        conn = db.get_connection()
        try:
            # Create user
            user_result, user_msg = AuthService.create_user(username, email, password, role)
            if user_result is None:
                return None, user_msg

            user_id = user_result

            # Create employee
            employee_id = Employee.create(
                employee_code=employee_code,
                full_name=full_name,
                email=email,
                phone=phone,
                department=department,
                designation=designation,
                status='Active',
                user_id=user_id
            )

            return {'user_id': user_id, 'employee_id': employee_id}, "User and employee created successfully"
        except Exception as e:
            return None, f"Failed to create user: {str(e)}"

    @staticmethod
    def update_user_password(user_id, current_password, new_password):
        """Update user password"""
        user = User.get_by_id(user_id)
        if not user:
            return False, "User not found"

        if not AuthService.verify_password(current_password, user.password_hash):
            return False, "Current password is incorrect"

        new_hash = AuthService.hash_password(new_password)
        User.update_password(user_id, new_hash)
        return True, "Password updated successfully"

    @staticmethod
    def reset_password(user_id, new_password):
        """Reset user password (admin only)"""
        user = User.get_by_id(user_id)
        if not user:
            return False, "User not found"

        new_hash = AuthService.hash_password(new_password)
        User.update_password(user_id, new_hash)
        return True, "Password reset successfully"

    @staticmethod
    def is_admin(user):
        """Check if user has admin role"""
        return user and user.role == 'Admin'

    @staticmethod
    def can_perform_action(user, action):
        """Check if user can perform a specific action based on role"""
        if not user:
            return False

        admin_actions = [
            'delete_product', 'delete_category', 'delete_supplier',
            'delete_employee', 'stock_adjustment', 'manage_users',
            'export_all_data', 'view_all_transactions'
        ]

        if action in admin_actions and user.role != 'Admin':
            return False

        return True

    @staticmethod
    def get_all_users():
        """Get all users"""
        return User.get_all()

    @staticmethod
    def delete_user(user_id):
        """Delete a user"""
        # Delete associated employee record first
        employee = db.fetch_one("SELECT id FROM employees WHERE user_id = ?", (user_id,))
        if employee:
            db.execute("DELETE FROM employees WHERE user_id = ?", (user_id,))

        return User.delete(user_id)
