"""
User Model
Handles user data operations
"""

import sys
sys.path.insert(0, '..')
from database.database import db


class User:
    """User model for authentication"""

    def __init__(self, id=None, username=None, email=None,
                 password_hash=None, role=None, created_at=None):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.role = role
        self.created_at = created_at

    @staticmethod
    def create(username, email, password_hash, role='Employee'):
        """Create a new user"""
        query = """
            INSERT INTO users (username, email, password_hash, role)
            VALUES (?, ?, ?, ?)
        """
        cursor = db.execute(query, (username, email, password_hash, role))
        db.commit()
        return cursor.lastrowid

    @staticmethod
    def get_by_username(username):
        """Get user by username"""
        query = "SELECT * FROM users WHERE username = ?"
        result = db.fetch_one(query, (username,))
        if result:
            return User(
                id=result['id'],
                username=result['username'],
                email=result['email'],
                password_hash=result['password_hash'],
                role=result['role'],
                created_at=result['created_at']
            )
        return None

    @staticmethod
    def get_by_id(user_id):
        """Get user by ID"""
        query = "SELECT * FROM users WHERE id = ?"
        result = db.fetch_one(query, (user_id,))
        if result:
            return User(
                id=result['id'],
                username=result['username'],
                email=result['email'],
                password_hash=result['password_hash'],
                role=result['role'],
                created_at=result['created_at']
            )
        return None

    @staticmethod
    def get_all():
        """Get all users"""
        query = "SELECT * FROM users ORDER BY username"
        results = db.fetch_all(query)
        return [User(
            id=r['id'],
            username=r['username'],
            email=r['email'],
            role=r['role'],
            created_at=r['created_at']
        ) for r in results]

    @staticmethod
    def update(user_id, **kwargs):
        """Update user details"""
        allowed_fields = ['username', 'email', 'role']
        updates = []
        values = []
        for field in allowed_fields:
            if field in kwargs:
                updates.append(f"{field} = ?")
                values.append(kwargs[field])
        if not updates:
            return False
        values.append(user_id)
        query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
        db.execute(query, values)
        db.commit()
        return True

    @staticmethod
    def update_password(user_id, password_hash):
        """Update user password"""
        query = "UPDATE users SET password_hash = ? WHERE id = ?"
        db.execute(query, (password_hash, user_id))
        db.commit()
        return True

    @staticmethod
    def delete(user_id):
        """Delete a user"""
        query = "DELETE FROM users WHERE id = ?"
        db.execute(query, (user_id,))
        db.commit()
        return True

    @staticmethod
    def username_exists(username, exclude_id=None):
        """Check if username exists"""
        if exclude_id:
            query = "SELECT COUNT(*) as count FROM users WHERE username = ? AND id != ?"
            result = db.fetch_one(query, (username, exclude_id))
        else:
            query = "SELECT COUNT(*) as count FROM users WHERE username = ?"
            result = db.fetch_one(query, (username,))
        return result['count'] > 0 if result else False

    @staticmethod
    def email_exists(email, exclude_id=None):
        """Check if email exists"""
        if exclude_id:
            query = "SELECT COUNT(*) as count FROM users WHERE email = ? AND id != ?"
            result = db.fetch_one(query, (email, exclude_id))
        else:
            query = "SELECT COUNT(*) as count FROM users WHERE email = ?"
            result = db.fetch_one(query, (email,))
        return result['count'] > 0 if result else False
