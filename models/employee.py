"""
Employee Model
Handles employee data operations
"""

import sys
sys.path.insert(0, '..')
from database.database import db


class Employee:
    """Employee model for staff management"""

    def __init__(self, id=None, employee_code=None, full_name=None, email=None,
                 phone=None, department=None, designation=None, joining_date=None,
                 status=None, user_id=None, created_at=None):
        self.id = id
        self.employee_code = employee_code
        self.full_name = full_name
        self.email = email
        self.phone = phone
        self.department = department
        self.designation = designation
        self.joining_date = joining_date
        self.status = status
        self.user_id = user_id
        self.created_at = created_at

    @staticmethod
    def create(employee_code, full_name, email=None, phone=None,
               department=None, designation=None, joining_date=None,
               status='Active', user_id=None):
        """Create a new employee"""
        query = """
            INSERT INTO employees (employee_code, full_name, email, phone,
                department, designation, joining_date, status, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        cursor = db.execute(query, (
            employee_code, full_name, email, phone,
            department, designation, joining_date, status, user_id
        ))
        db.commit()
        return cursor.lastrowid

    @staticmethod
    def get_by_id(employee_id):
        """Get employee by ID"""
        query = "SELECT * FROM employees WHERE id = ?"
        result = db.fetch_one(query, (employee_id,))
        if result:
            return Employee(**dict(result))
        return None

    @staticmethod
    def get_by_code(employee_code):
        """Get employee by employee code"""
        query = "SELECT * FROM employees WHERE employee_code = ?"
        result = db.fetch_one(query, (employee_code,))
        if result:
            return Employee(**dict(result))
        return None

    @staticmethod
    def get_all(active_only=False):
        """Get all employees"""
        if active_only:
            query = "SELECT * FROM employees WHERE status = 'Active' ORDER BY full_name"
        else:
            query = "SELECT * FROM employees ORDER BY full_name"
        results = db.fetch_all(query)
        return [Employee(**dict(r)) for r in results]

    @staticmethod
    def get_by_department(department):
        """Get employees by department"""
        query = "SELECT * FROM employees WHERE department = ? ORDER BY full_name"
        results = db.fetch_all(query, (department,))
        return [Employee(**dict(r)) for r in results]

    @staticmethod
    def search(search_term):
        """Search employees by name, code, or email"""
        query = """
            SELECT * FROM employees
            WHERE full_name LIKE ? OR employee_code LIKE ? OR email LIKE ?
            ORDER BY full_name
        """
        search_pattern = f"%{search_term}%"
        results = db.fetch_all(query, (search_pattern, search_pattern, search_pattern))
        return [Employee(**dict(r)) for r in results]

    @staticmethod
    def update(employee_id, **kwargs):
        """Update employee details"""
        allowed_fields = ['full_name', 'email', 'phone', 'department',
                         'designation', 'joining_date', 'status']
        updates = []
        values = []
        for field in allowed_fields:
            if field in kwargs:
                updates.append(f"{field} = ?")
                values.append(kwargs[field])
        if not updates:
            return False
        values.append(employee_id)
        query = f"UPDATE employees SET {', '.join(updates)} WHERE id = ?"
        db.execute(query, values)
        db.commit()
        return True

    @staticmethod
    def delete(employee_id):
        """Delete an employee"""
        query = "DELETE FROM employees WHERE id = ?"
        db.execute(query, (employee_id,))
        db.commit()
        return True

    @staticmethod
    def deactivate(employee_id):
        """Deactivate an employee"""
        query = "UPDATE employees SET status = 'Inactive' WHERE id = ?"
        db.execute(query, (employee_id,))
        db.commit()
        return True

    @staticmethod
    def activate(employee_id):
        """Activate an employee"""
        query = "UPDATE employees SET status = 'Active' WHERE id = ?"
        db.execute(query, (employee_id,))
        db.commit()
        return True

    @staticmethod
    def code_exists(employee_code, exclude_id=None):
        """Check if employee code exists"""
        if exclude_id:
            query = "SELECT COUNT(*) as count FROM employees WHERE employee_code = ? AND id != ?"
            result = db.fetch_one(query, (employee_code, exclude_id))
        else:
            query = "SELECT COUNT(*) as count FROM employees WHERE employee_code = ?"
            result = db.fetch_one(query, (employee_code,))
        return result['count'] > 0 if result else False

    @staticmethod
    def email_exists(email, exclude_id=None):
        """Check if employee email exists"""
        if not email:
            return False
        if exclude_id:
            query = "SELECT COUNT(*) as count FROM employees WHERE email = ? AND id != ?"
            result = db.fetch_one(query, (email, exclude_id))
        else:
            query = "SELECT COUNT(*) as count FROM employees WHERE email = ?"
            result = db.fetch_one(query, (email,))
        return result['count'] > 0 if result else False

    @staticmethod
    def count(active_only=True):
        """Count employees"""
        if active_only:
            result = db.fetch_one("SELECT COUNT(*) as count FROM employees WHERE status = 'Active'")
        else:
            result = db.fetch_one("SELECT COUNT(*) as count FROM employees")
        return result['count'] if result else 0

    @staticmethod
    def get_departments():
        """Get all unique departments"""
        query = "SELECT DISTINCT department FROM employees WHERE department IS NOT NULL ORDER BY department"
        results = db.fetch_all(query)
        return [r['department'] for r in results]
