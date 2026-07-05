"""
Transaction Model
Handles stock transaction operations
"""

import sys
sys.path.insert(0, '..')
from database.database import db


class StockTransaction:
    """Stock transaction model for tracking inventory changes"""

    TRANSACTION_TYPES = [
        'STOCK_IN', 'STOCK_OUT', 'ADJUSTMENT', 'DAMAGED',
        'EXPIRED', 'RETURN_TO_SUPPLIER', 'SALE', 'INTERNAL_USE'
    ]

    def __init__(self, id=None, product_id=None, transaction_type=None, quantity=None,
                 previous_quantity=None, new_quantity=None, employee_id=None,
                 supplier_id=None, reference_number=None, invoice_number=None,
                 notes=None, transaction_date=None, created_at=None,
                 product_name=None, employee_name=None, supplier_name=None, sku=None, **kwargs):
        self.id = id
        self.product_id = product_id
        self.transaction_type = transaction_type
        self.quantity = quantity
        self.previous_quantity = previous_quantity
        self.new_quantity = new_quantity
        self.employee_id = employee_id
        self.supplier_id = supplier_id
        self.reference_number = reference_number
        self.invoice_number = invoice_number
        self.notes = notes
        self.transaction_date = transaction_date
        self.created_at = created_at
        self.product_name = product_name
        self.employee_name = employee_name
        self.supplier_name = supplier_name
        self.sku = sku

    @staticmethod
    def create(product_id, transaction_type, quantity, previous_quantity, new_quantity,
               employee_id=None, supplier_id=None, reference_number=None,
               invoice_number=None, notes=None, transaction_date=None, auto_commit=True):
        """Create a new stock transaction"""
        query = """
            INSERT INTO stock_transactions (product_id, transaction_type, quantity,
                previous_quantity, new_quantity, employee_id, supplier_id,
                reference_number, invoice_number, notes, transaction_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        cursor = db.execute(query, (
            product_id, transaction_type, quantity,
            previous_quantity, new_quantity, employee_id, supplier_id,
            reference_number, invoice_number, notes, transaction_date
        ))
        if auto_commit:
            db.commit()
        return cursor.lastrowid

    @staticmethod
    def get_by_id(transaction_id):
        """Get transaction by ID"""
        query = """
            SELECT st.*, p.name as product_name, p.sku,
                   e.full_name as employee_name, s.company_name as supplier_name
            FROM stock_transactions st
            JOIN products p ON st.product_id = p.id
            LEFT JOIN employees e ON st.employee_id = e.id
            LEFT JOIN suppliers s ON st.supplier_id = s.id
            WHERE st.id = ?
        """
        result = db.fetch_one(query, (transaction_id,))
        if result:
            return StockTransaction(**dict(result))
        return None

    @staticmethod
    def get_all(limit=1000):
        """Get all transactions"""
        query = """
            SELECT st.*, p.name as product_name, p.sku,
                   e.full_name as employee_name, s.company_name as supplier_name
            FROM stock_transactions st
            JOIN products p ON st.product_id = p.id
            LEFT JOIN employees e ON st.employee_id = e.id
            LEFT JOIN suppliers s ON st.supplier_id = s.id
            ORDER BY st.created_at DESC
            LIMIT ?
        """
        results = db.fetch_all(query, (limit,))
        return [StockTransaction(**dict(r)) for r in results]

    @staticmethod
    def get_recent(limit=10):
        """Get recent transactions"""
        query = """
            SELECT st.*, p.name as product_name, p.sku,
                   e.full_name as employee_name, s.company_name as supplier_name
            FROM stock_transactions st
            JOIN products p ON st.product_id = p.id
            LEFT JOIN employees e ON st.employee_id = e.id
            LEFT JOIN suppliers s ON st.supplier_id = s.id
            ORDER BY st.created_at DESC
            LIMIT ?
        """
        results = db.fetch_all(query, (limit,))
        return [StockTransaction(**dict(r)) for r in results]

    @staticmethod
    def get_by_product(product_id, limit=100):
        """Get transactions for a product"""
        query = """
            SELECT st.*, p.name as product_name, p.sku,
                   e.full_name as employee_name, s.company_name as supplier_name
            FROM stock_transactions st
            JOIN products p ON st.product_id = p.id
            LEFT JOIN employees e ON st.employee_id = e.id
            LEFT JOIN suppliers s ON st.supplier_id = s.id
            WHERE st.product_id = ?
            ORDER BY st.created_at DESC
            LIMIT ?
        """
        results = db.fetch_all(query, (product_id, limit))
        return [StockTransaction(**dict(r)) for r in results]

    @staticmethod
    def get_by_employee(employee_id, limit=100):
        """Get transactions by employee"""
        query = """
            SELECT st.*, p.name as product_name, p.sku,
                   e.full_name as employee_name, s.company_name as supplier_name
            FROM stock_transactions st
            JOIN products p ON st.product_id = p.id
            LEFT JOIN employees e ON st.employee_id = e.id
            LEFT JOIN suppliers s ON st.supplier_id = s.id
            WHERE st.employee_id = ?
            ORDER BY st.created_at DESC
            LIMIT ?
        """
        results = db.fetch_all(query, (employee_id, limit))
        return [StockTransaction(**dict(r)) for r in results]

    @staticmethod
    def get_by_type(transaction_type, limit=100):
        """Get transactions by type"""
        query = """
            SELECT st.*, p.name as product_name, p.sku,
                   e.full_name as employee_name, s.company_name as supplier_name
            FROM stock_transactions st
            JOIN products p ON st.product_id = p.id
            LEFT JOIN employees e ON st.employee_id = e.id
            LEFT JOIN suppliers s ON st.supplier_id = s.id
            WHERE st.transaction_type = ?
            ORDER BY st.created_at DESC
            LIMIT ?
        """
        results = db.fetch_all(query, (transaction_type, limit))
        return [StockTransaction(**dict(r)) for r in results]

    @staticmethod
    def search_products(search_term, limit=100):
        """Search transactions by product name or SKU"""
        search_pattern = f"%{search_term}%"
        query = """
            SELECT st.*, p.name as product_name, p.sku,
                   e.full_name as employee_name, s.company_name as supplier_name
            FROM stock_transactions st
            JOIN products p ON st.product_id = p.id
            LEFT JOIN employees e ON st.employee_id = e.id
            LEFT JOIN suppliers s ON st.supplier_id = s.id
            WHERE p.name LIKE ? OR p.sku LIKE ?
            ORDER BY st.created_at DESC
            LIMIT ?
        """
        results = db.fetch_all(query, (search_pattern, search_pattern, limit))
        return [StockTransaction(**dict(r)) for r in results]

    @staticmethod
    def get_by_date_range(start_date, end_date, limit=1000):
        """Get transactions within date range"""
        query = """
            SELECT st.*, p.name as product_name, p.sku,
                   e.full_name as employee_name, s.company_name as supplier_name
            FROM stock_transactions st
            JOIN products p ON st.product_id = p.id
            LEFT JOIN employees e ON st.employee_id = e.id
            LEFT JOIN suppliers s ON st.supplier_id = s.id
            WHERE st.transaction_date BETWEEN ? AND ?
            ORDER BY st.created_at DESC
            LIMIT ?
        """
        results = db.fetch_all(query, (start_date, end_date, limit))
        return [StockTransaction(**dict(r)) for r in results]

    @staticmethod
    def get_filtered(product_id=None, transaction_type=None, employee_id=None,
                     supplier_id=None, start_date=None, end_date=None,
                     search_term=None, limit=500):
        """Get transactions with multiple filters"""
        conditions = []
        params = []

        if product_id:
            conditions.append("st.product_id = ?")
            params.append(product_id)

        if transaction_type:
            conditions.append("st.transaction_type = ?")
            params.append(transaction_type)

        if employee_id:
            conditions.append("st.employee_id = ?")
            params.append(employee_id)

        if supplier_id:
            conditions.append("st.supplier_id = ?")
            params.append(supplier_id)

        if start_date and end_date:
            conditions.append("st.transaction_date BETWEEN ? AND ?")
            params.extend([start_date, end_date])
        elif start_date:
            conditions.append("st.transaction_date >= ?")
            params.append(start_date)
        elif end_date:
            conditions.append("st.transaction_date <= ?")
            params.append(end_date)

        if search_term:
            conditions.append("(p.name LIKE ? OR p.sku LIKE ?)")
            search_pattern = f"%{search_term}%"
            params.extend([search_pattern, search_pattern])

        where_clause = " AND ".join(conditions) if conditions else "1=1"

        query = f"""
            SELECT st.*, p.name as product_name, p.sku,
                   e.full_name as employee_name, s.company_name as supplier_name
            FROM stock_transactions st
            JOIN products p ON st.product_id = p.id
            LEFT JOIN employees e ON st.employee_id = e.id
            LEFT JOIN suppliers s ON st.supplier_id = s.id
            WHERE {where_clause}
            ORDER BY st.created_at DESC
            LIMIT ?
        """
        params.append(limit)
        results = db.fetch_all(query, params)
        return [StockTransaction(**dict(r)) for r in results]

    @staticmethod
    def get_today_totals():
        """Get today's stock in and stock out totals"""
        query = """
            SELECT
                COALESCE(SUM(CASE WHEN transaction_type = 'STOCK_IN' THEN quantity ELSE 0 END), 0) as stock_in_total,
                COALESCE(SUM(CASE WHEN transaction_type IN ('STOCK_OUT', 'SALE', 'DAMAGED', 'EXPIRED', 'INTERNAL_USE') THEN quantity ELSE 0 END), 0) as stock_out_total
            FROM stock_transactions
            WHERE date(created_at) = date('now')
        """
        return db.fetch_one(query)

    @staticmethod
    def get_stock_in_today():
        """Get total stock in today"""
        result = db.fetch_one(
            "SELECT COALESCE(SUM(quantity), 0) as total FROM stock_transactions WHERE transaction_type = 'STOCK_IN' AND date(created_at) = date('now')"
        )
        return result['total'] if result else 0

    @staticmethod
    def get_stock_out_today():
        """Get total stock out today"""
        result = db.fetch_one(
            "SELECT COALESCE(SUM(quantity), 0) as total FROM stock_transactions WHERE transaction_type IN ('STOCK_OUT', 'SALE', 'DAMAGED', 'EXPIRED', 'INTERNAL_USE') AND date(created_at) = date('now')"
        )
        return result['total'] if result else 0

    @staticmethod
    def count():
        """Count total transactions"""
        result = db.fetch_one("SELECT COUNT(*) as count FROM stock_transactions")
        return result['count'] if result else 0


class ActivityLog:
    """Activity log model for tracking user actions"""

    def __init__(self, id=None, user_id=None, action=None, entity_type=None,
                 entity_id=None, description=None, created_at=None, username=None):
        self.id = id
        self.user_id = user_id
        self.action = action
        self.entity_type = entity_type
        self.entity_id = entity_id
        self.description = description
        self.created_at = created_at
        self.username = username

    @staticmethod
    def create(user_id, action, entity_type=None, entity_id=None, description=None, auto_commit=True):
        """Create a new activity log"""
        query = """
            INSERT INTO activity_logs (user_id, action, entity_type, entity_id, description)
            VALUES (?, ?, ?, ?, ?)
        """
        cursor = db.execute(query, (user_id, action, entity_type, entity_id, description))
        if auto_commit:
            db.commit()
        return cursor.lastrowid

    @staticmethod
    def get_by_user(user_id, limit=100):
        """Get activity logs for a user"""
        query = """
            SELECT al.*, u.username
            FROM activity_logs al
            LEFT JOIN users u ON al.user_id = u.id
            WHERE al.user_id = ?
            ORDER BY al.created_at DESC
            LIMIT ?
        """
        results = db.fetch_all(query, (user_id, limit))
        return [ActivityLog(**dict(r)) for r in results]

    @staticmethod
    def get_recent(limit=50):
        """Get recent activity logs"""
        query = """
            SELECT al.*, u.username
            FROM activity_logs al
            LEFT JOIN users u ON al.user_id = u.id
            ORDER BY al.created_at DESC
            LIMIT ?
        """
        results = db.fetch_all(query, (limit,))
        return [ActivityLog(**dict(r)) for r in results]

    @staticmethod
    def get_employee_activity(employee_id, limit=100):
        """Get activity for an employee through their user account"""
        query = """
            SELECT al.*, u.username
            FROM activity_logs al
            LEFT JOIN users u ON al.user_id = u.id
            LEFT JOIN employees e ON e.user_id = u.id
            WHERE e.id = ?
            ORDER BY al.created_at DESC
            LIMIT ?
        """
        results = db.fetch_all(query, (employee_id, limit))
        return [ActivityLog(**dict(r)) for r in results]
