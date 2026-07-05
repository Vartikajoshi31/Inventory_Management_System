"""
Category Model
Handles category data operations
"""

import sys
sys.path.insert(0, '..')
from database.database import db


class Category:
    """Category model for product categorization"""

    def __init__(self, id=None, name=None, description=None, created_at=None):
        self.id = id
        self.name = name
        self.description = description
        self.created_at = created_at

    @staticmethod
    def create(name, description=None):
        """Create a new category"""
        query = "INSERT INTO categories (name, description) VALUES (?, ?)"
        cursor = db.execute(query, (name, description))
        db.commit()
        return cursor.lastrowid

    @staticmethod
    def get_by_id(category_id):
        """Get category by ID"""
        query = "SELECT * FROM categories WHERE id = ?"
        result = db.fetch_one(query, (category_id,))
        if result:
            return Category(
                id=result['id'],
                name=result['name'],
                description=result['description'],
                created_at=result['created_at']
            )
        return None

    @staticmethod
    def get_by_name(name):
        """Get category by name"""
        query = "SELECT * FROM categories WHERE name = ?"
        result = db.fetch_one(query, (name,))
        if result:
            return Category(
                id=result['id'],
                name=result['name'],
                description=result['description'],
                created_at=result['created_at']
            )
        return None

    @staticmethod
    def get_all():
        """Get all categories"""
        query = "SELECT * FROM categories ORDER BY name"
        results = db.fetch_all(query)
        return [Category(
            id=r['id'],
            name=r['name'],
            description=r['description'],
            created_at=r['created_at']
        ) for r in results]

    @staticmethod
    def search(search_term):
        """Search categories by name or description"""
        query = """
            SELECT * FROM categories
            WHERE name LIKE ? OR description LIKE ?
            ORDER BY name
        """
        search_pattern = f"%{search_term}%"
        results = db.fetch_all(query, (search_pattern, search_pattern))
        return [Category(
            id=r['id'],
            name=r['name'],
            description=r['description'],
            created_at=r['created_at']
        ) for r in results]

    @staticmethod
    def update(category_id, name=None, description=None):
        """Update category details"""
        updates = []
        values = []
        if name:
            updates.append("name = ?")
            values.append(name)
        if description is not None:
            updates.append("description = ?")
            values.append(description)

        if not updates:
            return False

        values.append(category_id)
        query = f"UPDATE categories SET {', '.join(updates)} WHERE id = ?"
        db.execute(query, values)
        db.commit()
        return True

    @staticmethod
    def delete(category_id):
        """Delete a category"""
        # First update products to have NULL category
        db.execute("UPDATE products SET category_id = NULL WHERE category_id = ?", (category_id,))
        query = "DELETE FROM categories WHERE id = ?"
        db.execute(query, (category_id,))
        db.commit()
        return True

    @staticmethod
    def name_exists(name, exclude_id=None):
        """Check if category name exists"""
        if exclude_id:
            query = "SELECT COUNT(*) as count FROM categories WHERE name = ? AND id != ?"
            result = db.fetch_one(query, (name, exclude_id))
        else:
            query = "SELECT COUNT(*) as count FROM categories WHERE name = ?"
            result = db.fetch_one(query, (name,))
        return result['count'] > 0 if result else False

    @staticmethod
    def get_product_count(category_id):
        """Get number of products in category"""
        query = "SELECT COUNT(*) as count FROM products WHERE category_id = ?"
        result = db.fetch_one(query, (category_id,))
        return result['count'] if result else 0

    @staticmethod
    def get_total_units(category_id):
        """Get total units in category"""
        query = "SELECT SUM(quantity) as total FROM products WHERE category_id = ?"
        result = db.fetch_one(query, (category_id,))
        return result['total'] if result and result['total'] else 0

    @staticmethod
    def get_total_value(category_id):
        """Get total inventory value for category"""
        query = """
            SELECT SUM(quantity * purchase_price) as total
            FROM products WHERE category_id = ?
        """
        result = db.fetch_one(query, (category_id,))
        return result['total'] if result and result['total'] else 0

    @staticmethod
    def count():
        """Count total categories"""
        result = db.fetch_one("SELECT COUNT(*) as count FROM categories")
        return result['count'] if result else 0

    @staticmethod
    def get_with_stats():
        """Get categories with product statistics"""
        query = """
            SELECT c.id, c.name, c.description, c.created_at,
                   COUNT(p.id) as product_count,
                   COALESCE(SUM(p.quantity), 0) as total_units,
                   COALESCE(SUM(p.quantity * p.purchase_price), 0) as total_value
            FROM categories c
            LEFT JOIN products p ON c.id = p.category_id
            GROUP BY c.id
            ORDER BY c.name
        """
        return db.fetch_all(query)
