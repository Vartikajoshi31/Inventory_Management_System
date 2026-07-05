"""
Supplier Model
Handles supplier data operations
"""

import sys
sys.path.insert(0, '..')
from database.database import db


class Supplier:
    """Supplier model for managing suppliers"""

    def __init__(self, id=None, company_name=None, contact_person=None,
                 email=None, phone=None, address=None, city=None,
                 status=None, created_at=None):
        self.id = id
        self.company_name = company_name
        self.contact_person = contact_person
        self.email = email
        self.phone = phone
        self.address = address
        self.city = city
        self.status = status
        self.created_at = created_at

    @staticmethod
    def create(company_name, contact_person=None, email=None, phone=None,
               address=None, city=None, status='Active'):
        """Create a new supplier"""
        query = """
            INSERT INTO suppliers (company_name, contact_person, email, phone, address, city, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        cursor = db.execute(query, (company_name, contact_person, email, phone, address, city, status))
        db.commit()
        return cursor.lastrowid

    @staticmethod
    def get_by_id(supplier_id):
        """Get supplier by ID"""
        query = "SELECT * FROM suppliers WHERE id = ?"
        result = db.fetch_one(query, (supplier_id,))
        if result:
            return Supplier(
                id=result['id'],
                company_name=result['company_name'],
                contact_person=result['contact_person'],
                email=result['email'],
                phone=result['phone'],
                address=result['address'],
                city=result['city'],
                status=result['status'],
                created_at=result['created_at']
            )
        return None

    @staticmethod
    def get_all(active_only=False):
        """Get all suppliers"""
        if active_only:
            query = "SELECT * FROM suppliers WHERE status = 'Active' ORDER BY company_name"
        else:
            query = "SELECT * FROM suppliers ORDER BY company_name"
        results = db.fetch_all(query)
        return [Supplier(
            id=r['id'],
            company_name=r['company_name'],
            contact_person=r['contact_person'],
            email=r['email'],
            phone=r['phone'],
            address=r['address'],
            city=r['city'],
            status=r['status'],
            created_at=r['created_at']
        ) for r in results]

    @staticmethod
    def search(search_term):
        """Search suppliers by company name, contact person, or email"""
        query = """
            SELECT * FROM suppliers
            WHERE company_name LIKE ? OR contact_person LIKE ? OR email LIKE ?
            ORDER BY company_name
        """
        search_pattern = f"%{search_term}%"
        results = db.fetch_all(query, (search_pattern, search_pattern, search_pattern))
        return [Supplier(
            id=r['id'],
            company_name=r['company_name'],
            contact_person=r['contact_person'],
            email=r['email'],
            phone=r['phone'],
            address=r['address'],
            city=r['city'],
            status=r['status'],
            created_at=r['created_at']
        ) for r in results]

    @staticmethod
    def update(supplier_id, **kwargs):
        """Update supplier details"""
        allowed_fields = ['company_name', 'contact_person', 'email', 'phone',
                         'address', 'city', 'status']
        updates = []
        values = []
        for field in allowed_fields:
            if field in kwargs:
                updates.append(f"{field} = ?")
                values.append(kwargs[field])
        if not updates:
            return False
        values.append(supplier_id)
        query = f"UPDATE suppliers SET {', '.join(updates)} WHERE id = ?"
        db.execute(query, values)
        db.commit()
        return True

    @staticmethod
    def delete(supplier_id):
        """Delete a supplier"""
        # Update products to have NULL supplier
        db.execute("UPDATE products SET supplier_id = NULL WHERE supplier_id = ?", (supplier_id,))
        query = "DELETE FROM suppliers WHERE id = ?"
        db.execute(query, (supplier_id,))
        db.commit()
        return True

    @staticmethod
    def deactivate(supplier_id):
        """Deactivate a supplier"""
        query = "UPDATE suppliers SET status = 'Inactive' WHERE id = ?"
        db.execute(query, (supplier_id,))
        db.commit()
        return True

    @staticmethod
    def activate(supplier_id):
        """Activate a supplier"""
        query = "UPDATE suppliers SET status = 'Active' WHERE id = ?"
        db.execute(query, (supplier_id,))
        db.commit()
        return True

    @staticmethod
    def count(active_only=True):
        """Count suppliers"""
        if active_only:
            result = db.fetch_one("SELECT COUNT(*) as count FROM suppliers WHERE status = 'Active'")
        else:
            result = db.fetch_one("SELECT COUNT(*) as count FROM suppliers")
        return result['count'] if result else 0

    @staticmethod
    def get_product_count(supplier_id):
        """Get number of products from supplier"""
        query = "SELECT COUNT(*) as count FROM products WHERE supplier_id = ?"
        result = db.fetch_one(query, (supplier_id,))
        return result['count'] if result else 0

    @staticmethod
    def get_products(supplier_id):
        """Get all products from a supplier"""
        query = """
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.supplier_id = ?
            ORDER BY p.name
        """
        return db.fetch_all(query, (supplier_id,))

    @staticmethod
    def get_stock_in_history(supplier_id, limit=50):
        """Get stock in history for supplier"""
        query = """
            SELECT st.*, p.name as product_name, p.sku, e.full_name as employee_name
            FROM stock_transactions st
            JOIN products p ON st.product_id = p.id
            LEFT JOIN employees e ON st.employee_id = e.id
            WHERE st.supplier_id = ? AND st.transaction_type = 'STOCK_IN'
            ORDER BY st.created_at DESC
            LIMIT ?
        """
        return db.fetch_all(query, (supplier_id, limit))
