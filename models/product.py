"""
Product Model
Handles product data operations
"""

import sys
sys.path.insert(0, '..')
from database.database import db


class Product:
    """Product model for inventory items"""

    def __init__(self, id=None, sku=None, name=None, description=None,
                 category_id=None, supplier_id=None, purchase_price=None,
                 selling_price=None, quantity=None, min_stock_level=None,
                 max_stock_level=None, unit=None, location=None,
                 is_active=None, created_at=None, updated_at=None,
                 category_name=None, supplier_name=None):
        self.id = id
        self.sku = sku
        self.name = name
        self.description = description
        self.category_id = category_id
        self.supplier_id = supplier_id
        self.purchase_price = purchase_price
        self.selling_price = selling_price
        self.quantity = quantity
        self.min_stock_level = min_stock_level
        self.max_stock_level = max_stock_level
        self.unit = unit
        self.location = location
        self.is_active = is_active
        self.created_at = created_at
        self.updated_at = updated_at
        self.category_name = category_name
        self.supplier_name = supplier_name

    @staticmethod
    def create(sku, name, description=None, category_id=None, supplier_id=None,
               purchase_price=0, selling_price=0, quantity=0, min_stock_level=5,
               max_stock_level=100, unit='pcs', location=None):
        """Create a new product"""
        query = """
            INSERT INTO products (sku, name, description, category_id, supplier_id,
                purchase_price, selling_price, quantity, min_stock_level,
                max_stock_level, unit, location)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        cursor = db.execute(query, (
            sku, name, description, category_id, supplier_id,
            purchase_price, selling_price, quantity, min_stock_level,
            max_stock_level, unit, location
        ))
        db.commit()
        return cursor.lastrowid

    @staticmethod
    def get_by_id(product_id):
        """Get product by ID"""
        query = """
            SELECT p.*, c.name as category_name, s.company_name as supplier_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE p.id = ?
        """
        result = db.fetch_one(query, (product_id,))
        if result:
            return Product(**dict(result))
        return None

    @staticmethod
    def get_by_sku(sku):
        """Get product by SKU"""
        query = """
            SELECT p.*, c.name as category_name, s.company_name as supplier_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE p.sku = ?
        """
        result = db.fetch_one(query, (sku,))
        if result:
            return Product(**dict(result))
        return None

    @staticmethod
    def get_all(active_only=True):
        """Get all products"""
        if active_only:
            query = """
                SELECT p.*, c.name as category_name, s.company_name as supplier_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE p.is_active = 1
                ORDER BY p.name
            """
        else:
            query = """
                SELECT p.*, c.name as category_name, s.company_name as supplier_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                ORDER BY p.name
            """
        results = db.fetch_all(query)
        return [Product(**dict(r)) for r in results]

    @staticmethod
    def search(search_term, active_only=True):
        """Search products by name or SKU"""
        search_pattern = f"%{search_term}%"
        if active_only:
            query = """
                SELECT p.*, c.name as category_name, s.company_name as supplier_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE p.is_active = 1 AND (p.name LIKE ? OR p.sku LIKE ?)
                ORDER BY p.name
            """
        else:
            query = """
                SELECT p.*, c.name as category_name, s.company_name as supplier_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE p.name LIKE ? OR p.sku LIKE ?
                ORDER BY p.name
            """
        results = db.fetch_all(query, (search_pattern, search_pattern))
        return [Product(**dict(r)) for r in results]

    @staticmethod
    def get_by_category(category_id, active_only=True):
        """Get products by category"""
        if active_only:
            query = """
                SELECT p.*, c.name as category_name, s.company_name as supplier_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE p.is_active = 1 AND p.category_id = ?
                ORDER BY p.name
            """
        else:
            query = """
                SELECT p.*, c.name as category_name, s.company_name as supplier_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE p.category_id = ?
                ORDER BY p.name
            """
        results = db.fetch_all(query, (category_id,))
        return [Product(**dict(r)) for r in results]

    @staticmethod
    def get_by_supplier(supplier_id, active_only=True):
        """Get products by supplier"""
        if active_only:
            query = """
                SELECT p.*, c.name as category_name, s.company_name as supplier_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE p.is_active = 1 AND p.supplier_id = ?
                ORDER BY p.name
            """
        else:
            query = """
                SELECT p.*, c.name as category_name, s.company_name as supplier_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                WHERE p.supplier_id = ?
                ORDER BY p.name
            """
        results = db.fetch_all(query, (supplier_id,))
        return [Product(**dict(r)) for r in results]

    @staticmethod
    def update(product_id, auto_commit=True, **kwargs):
        """Update product details"""
        allowed_fields = ['name', 'description', 'category_id', 'supplier_id',
                         'purchase_price', 'selling_price', 'quantity',
                         'min_stock_level', 'max_stock_level', 'unit', 'location']
        updates = []
        values = []
        for field in allowed_fields:
            if field in kwargs:
                updates.append(f"{field} = ?")
                values.append(kwargs[field])

        if not updates:
            return False

        updates.append("updated_at = CURRENT_TIMESTAMP")
        values.append(product_id)
        query = f"UPDATE products SET {', '.join(updates)} WHERE id = ?"
        db.execute(query, values)
        if auto_commit:
            db.commit()
        return True

    @staticmethod
    def update_quantity(product_id, new_quantity, auto_commit=True):
        """Update product quantity"""
        query = "UPDATE products SET quantity = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        db.execute(query, (new_quantity, product_id))
        if auto_commit:
            db.commit()
        return True

    @staticmethod
    def delete(product_id):
        """Soft delete a product"""
        query = "UPDATE products SET is_active = 0 WHERE id = ?"
        db.execute(query, (product_id,))
        db.commit()
        return True

    @staticmethod
    def restore(product_id):
        """Restore a deleted product"""
        query = "UPDATE products SET is_active = 1 WHERE id = ?"
        db.execute(query, (product_id,))
        db.commit()
        return True

    @staticmethod
    def hard_delete(product_id):
        """Permanently delete a product"""
        query = "DELETE FROM products WHERE id = ?"
        db.execute(query, (product_id,))
        db.commit()
        return True

    @staticmethod
    def sku_exists(sku, exclude_id=None):
        """Check if SKU exists"""
        if exclude_id:
            query = "SELECT COUNT(*) as count FROM products WHERE sku = ? AND id != ?"
            result = db.fetch_one(query, (sku, exclude_id))
        else:
            query = "SELECT COUNT(*) as count FROM products WHERE sku = ?"
            result = db.fetch_one(query, (sku,))
        return result['count'] > 0 if result else False

    @staticmethod
    def count(active_only=True):
        """Count products"""
        if active_only:
            result = db.fetch_one("SELECT COUNT(*) as count FROM products WHERE is_active = 1")
        else:
            result = db.fetch_one("SELECT COUNT(*) as count FROM products")
        return result['count'] if result else 0

    @staticmethod
    def get_total_quantity(active_only=True):
        """Get total quantity across all products"""
        if active_only:
            result = db.fetch_one("SELECT SUM(quantity) as total FROM products WHERE is_active = 1")
        else:
            result = db.fetch_one("SELECT SUM(quantity) as total FROM products")
        return result['total'] if result and result['total'] else 0

    @staticmethod
    def get_total_value(active_only=True):
        """Get total inventory value"""
        if active_only:
            result = db.fetch_one("SELECT SUM(quantity * purchase_price) as total FROM products WHERE is_active = 1")
        else:
            result = db.fetch_one("SELECT SUM(quantity * purchase_price) as total FROM products")
        return result['total'] if result and result['total'] else 0

    @staticmethod
    def get_low_stock_products():
        """Get products with low stock"""
        query = """
            SELECT p.*, c.name as category_name, s.company_name as supplier_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE p.is_active = 1 AND p.quantity > 0 AND p.quantity <= p.min_stock_level
            ORDER BY p.quantity
        """
        results = db.fetch_all(query)
        return [Product(**dict(r)) for r in results]

    @staticmethod
    def get_out_of_stock_products():
        """Get products out of stock"""
        query = """
            SELECT p.*, c.name as category_name, s.company_name as supplier_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE p.is_active = 1 AND p.quantity = 0
            ORDER BY p.name
        """
        results = db.fetch_all(query)
        return [Product(**dict(r)) for r in results]

    @staticmethod
    def get_in_stock_products():
        """Get products with adequate stock"""
        query = """
            SELECT p.*, c.name as category_name, s.company_name as supplier_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE p.is_active = 1 AND p.quantity > p.min_stock_level
            ORDER BY p.name
        """
        results = db.fetch_all(query)
        return [Product(**dict(r)) for r in results]

    @staticmethod
    def count_low_stock():
        """Count low stock products"""
        result = db.fetch_one(
            "SELECT COUNT(*) as count FROM products WHERE is_active = 1 AND quantity > 0 AND quantity <= min_stock_level"
        )
        return result['count'] if result else 0

    @staticmethod
    def count_out_of_stock():
        """Count out of stock products"""
        result = db.fetch_one(
            "SELECT COUNT(*) as count FROM products WHERE is_active = 1 AND quantity = 0"
        )
        return result['count'] if result else 0

    @staticmethod
    def get_for_reorder_report():
        """Get products needing reorder with supplier info"""
        query = """
            SELECT p.*, c.name as category_name, s.company_name as supplier_name,
                   s.phone as supplier_phone,
                   (p.max_stock_level - p.quantity) as suggested_reorder,
                   s.contact_person, s.email as supplier_email
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE p.is_active = 1 AND p.quantity <= p.min_stock_level
            ORDER BY p.quantity
        """
        return db.fetch_all(query)

    def get_stock_status(self):
        """Get stock status for this product"""
        if self.quantity == 0:
            return 'Out of Stock'
        elif self.quantity <= self.min_stock_level:
            return 'Low Stock'
        else:
            return 'In Stock'

    def calculate_value(self):
        """Calculate total value for this product"""
        if self.quantity and self.purchase_price:
            return self.quantity * self.purchase_price
        return 0
