"""
Report Service
Handles report generation and data exports
"""

import sys
sys.path.insert(0, '..')
from database.database import db
from models.product import Product
from models.category import Category
from models.supplier import Supplier
from models.employee import Employee
from models.transaction import StockTransaction
from utils.helpers import export_to_csv, format_currency, get_current_date
import os


class ReportService:
    """Service for generating reports"""

    @staticmethod
    def get_current_stock_report(category_id=None, supplier_id=None, stock_status=None):
        """Get current stock report with filters"""
        conditions = ["p.is_active = 1"]
        params = []

        if category_id:
            conditions.append("p.category_id = ?")
            params.append(category_id)

        if supplier_id:
            conditions.append("p.supplier_id = ?")
            params.append(supplier_id)

        if stock_status == 'low_stock':
            conditions.append("p.quantity > 0 AND p.quantity <= p.min_stock_level")
        elif stock_status == 'out_of_stock':
            conditions.append("p.quantity = 0")
        elif stock_status == 'in_stock':
            conditions.append("p.quantity > p.min_stock_level")

        where_clause = " AND ".join(conditions)

        query = f"""
            SELECT p.id, p.sku, p.name, c.name as category, s.company_name as supplier,
                   p.quantity, p.unit, p.purchase_price, p.selling_price,
                   (p.quantity * p.purchase_price) as total_value,
                   CASE
                       WHEN p.quantity = 0 THEN 'Out of Stock'
                       WHEN p.quantity <= p.min_stock_level THEN 'Low Stock'
                       ELSE 'In Stock'
                   END as stock_status,
                   p.updated_at as last_updated
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE {where_clause}
            ORDER BY p.name
        """

        return db.fetch_all(query, params)

    @staticmethod
    def get_low_stock_report():
        """Get low stock products report"""
        return Product.get_for_reorder_report()

    @staticmethod
    def get_out_of_stock_report():
        """Get out of stock products report"""
        query = """
            SELECT p.id, p.sku, p.name, c.name as category, s.company_name as supplier,
                   p.min_stock_level, s.phone as supplier_phone, s.email as supplier_email
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE p.is_active = 1 AND p.quantity = 0
            ORDER BY p.name
        """
        return db.fetch_all(query)

    @staticmethod
    def get_stock_movement_report(start_date, end_date, transaction_type=None,
                                 product_id=None, employee_id=None):
        """Get stock movement report"""
        conditions = ["1=1"]
        params = []

        if start_date:
            conditions.append("st.transaction_date >= ?")
            params.append(start_date)

        if end_date:
            conditions.append("st.transaction_date <= ?")
            params.append(end_date)

        if transaction_type:
            conditions.append("st.transaction_type = ?")
            params.append(transaction_type)

        if product_id:
            conditions.append("st.product_id = ?")
            params.append(product_id)

        if employee_id:
            conditions.append("st.employee_id = ?")
            params.append(employee_id)

        where_clause = " AND ".join(conditions)

        query = f"""
            SELECT st.id, st.transaction_date, p.sku, p.name as product_name,
                   st.transaction_type, st.quantity, st.previous_quantity,
                   st.new_quantity, e.full_name as employee_name,
                   s.company_name as supplier_name, st.reference_number, st.notes
            FROM stock_transactions st
            JOIN products p ON st.product_id = p.id
            LEFT JOIN employees e ON st.employee_id = e.id
            LEFT JOIN suppliers s ON st.supplier_id = s.id
            WHERE {where_clause}
            ORDER BY st.transaction_date DESC, st.created_at DESC
        """

        return db.fetch_all(query, params)

    @staticmethod
    def get_inventory_valuation_report(category_id=None, supplier_id=None):
        """Get inventory valuation report"""
        conditions = ["p.is_active = 1"]
        params = []

        if category_id:
            conditions.append("p.category_id = ?")
            params.append(category_id)

        if supplier_id:
            conditions.append("p.supplier_id = ?")
            params.append(supplier_id)

        where_clause = " AND ".join(conditions)

        query = f"""
            SELECT p.id, p.sku, p.name, c.name as category,
                   p.quantity, p.purchase_price, p.selling_price,
                   (p.quantity * p.purchase_price) as cost_value,
                   (p.quantity * p.selling_price) as retail_value,
                   ((p.selling_price - p.purchase_price) * p.quantity) as potential_profit
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            WHERE {where_clause}
            ORDER BY (p.quantity * p.purchase_price) DESC
        """

        return db.fetch_all(query, params)

    @staticmethod
    def get_category_wise_report():
        """Get inventory summary by category"""
        query = """
            SELECT c.id, c.name as category,
                   COUNT(p.id) as product_count,
                   COALESCE(SUM(p.quantity), 0) as total_units,
                   COALESCE(SUM(p.quantity * p.purchase_price), 0) as total_value,
                   COALESCE(SUM(CASE WHEN p.quantity <= p.min_stock_level AND p.quantity > 0 THEN 1 ELSE 0 END), 0) as low_stock_count,
                   COALESCE(SUM(CASE WHEN p.quantity = 0 THEN 1 ELSE 0 END), 0) as out_of_stock_count
            FROM categories c
            LEFT JOIN products p ON c.id = p.category_id AND p.is_active = 1
            GROUP BY c.id
            ORDER BY c.name
        """

        return db.fetch_all(query)

    @staticmethod
    def get_supplier_wise_report():
        """Get inventory summary by supplier"""
        query = """
            SELECT s.id, s.company_name as supplier, s.status,
                   COUNT(p.id) as product_count,
                   COALESCE(SUM(p.quantity), 0) as total_units,
                   COALESCE(SUM(p.quantity * p.purchase_price), 0) as total_value,
                   s.contact_person, s.phone, s.email
            FROM suppliers s
            LEFT JOIN products p ON s.id = p.supplier_id AND p.is_active = 1
            GROUP BY s.id
            ORDER BY s.company_name
        """

        return db.fetch_all(query)

    @staticmethod
    def get_employee_activity_report(employee_id=None, start_date=None, end_date=None):
        """Get employee activity report"""
        conditions = ["1=1"]
        params = []

        if employee_id:
            conditions.append("st.employee_id = ?")
            params.append(employee_id)

        if start_date:
            conditions.append("st.transaction_date >= ?")
            params.append(start_date)

        if end_date:
            conditions.append("st.transaction_date <= ?")
            params.append(end_date)

        where_clause = " AND ".join(conditions)

        query = f"""
            SELECT e.id, e.employee_code, e.full_name, e.department,
                   COUNT(st.id) as total_transactions,
                   COALESCE(SUM(CASE WHEN st.transaction_type = 'STOCK_IN' THEN st.quantity ELSE 0 END), 0) as stock_in_qty,
                   COALESCE(SUM(CASE WHEN st.transaction_type IN ('STOCK_OUT', 'SALE', 'DAMAGED', 'EXPIRED', 'INTERNAL_USE') THEN st.quantity ELSE 0 END), 0) as stock_out_qty,
                   COALESCE(SUM(CASE WHEN st.transaction_type = 'ADJUSTMENT' THEN 1 ELSE 0 END), 0) as adjustment_count
            FROM employees e
            LEFT JOIN stock_transactions st ON e.id = st.employee_id
            WHERE {where_clause}
            GROUP BY e.id
            ORDER BY e.full_name
        """

        return db.fetch_all(query, params)

    @staticmethod
    def get_transaction_summary_report(start_date=None, end_date=None):
        """Get transaction summary statistics"""
        conditions = ["1=1"]
        params = []

        if start_date:
            conditions.append("transaction_date >= ?")
            params.append(start_date)

        if end_date:
            conditions.append("transaction_date <= ?")
            params.append(end_date)

        where_clause = " AND ".join(conditions)

        query = f"""
            SELECT
                transaction_type,
                COUNT(*) as transaction_count,
                SUM(quantity) as total_quantity
            FROM stock_transactions
            WHERE {where_clause}
            GROUP BY transaction_type
            ORDER BY transaction_type
        """

        return db.fetch_all(query, params)

    @staticmethod
    def export_report(report_data, filename, headers=None):
        """Export report to CSV file"""
        try:
            exports_dir = 'exports'
            if not os.path.exists(exports_dir):
                os.makedirs(exports_dir)

            filepath = export_to_csv(report_data, filename, headers, exports_dir)
            return True, filepath
        except Exception as e:
            return False, str(e)

    @staticmethod
    def get_stock_by_category_chart_data():
        """Get data for stock quantity by category chart"""
        query = """
            SELECT c.name as category, SUM(p.quantity) as total_quantity
            FROM categories c
            LEFT JOIN products p ON c.id = p.category_id AND p.is_active = 1
            GROUP BY c.id
            HAVING total_quantity > 0
            ORDER BY total_quantity DESC
            LIMIT 10
        """

        results = db.fetch_all(query)
        categories = [r['category'] for r in results if r['category']]
        quantities = [r['total_quantity'] for r in results]
        return categories, quantities

    @staticmethod
    def get_inventory_value_by_category_chart_data():
        """Get data for inventory value by category chart"""
        query = """
            SELECT c.name as category, SUM(p.quantity * p.purchase_price) as total_value
            FROM categories c
            LEFT JOIN products p ON c.id = p.category_id AND p.is_active = 1
            GROUP BY c.id
            HAVING total_value > 0
            ORDER BY total_value DESC
            LIMIT 10
        """

        results = db.fetch_all(query)
        categories = [r['category'] for r in results if r['category']]
        values = [r['total_value'] for r in results]
        return categories, values

    @staticmethod
    def get_stock_in_vs_out_chart_data(days=7):
        """Get data for stock in vs stock out chart"""
        query = """
            SELECT
                date(created_at) as day,
                COALESCE(SUM(CASE WHEN transaction_type = 'STOCK_IN' THEN quantity ELSE 0 END), 0) as stock_in,
                COALESCE(SUM(CASE WHEN transaction_type IN ('STOCK_OUT', 'SALE', 'DAMAGED', 'INTERNAL_USE') THEN quantity ELSE 0 END), 0) as stock_out
            FROM stock_transactions
            WHERE created_at >= datetime('now', ?)
            GROUP BY date(created_at)
            ORDER BY day
        """

        results = db.fetch_all(query, (f'-{days} days',))
        dates = [r['day'] for r in results]
        stock_in = [r['stock_in'] for r in results]
        stock_out = [r['stock_out'] for r in results]

        return dates, stock_in, stock_out

    @staticmethod
    def get_monthly_transaction_trend():
        """Get monthly transaction trend data"""
        query = """
            SELECT
                strftime('%Y-%m', created_at) as month,
                COUNT(*) as transaction_count,
                SUM(CASE WHEN transaction_type = 'STOCK_IN' THEN quantity ELSE 0 END) as stock_in,
                SUM(CASE WHEN transaction_type IN ('STOCK_OUT', 'SALE') THEN quantity ELSE 0 END) as stock_out
            FROM stock_transactions
            WHERE created_at >= datetime('now', '-12 months')
            GROUP BY strftime('%Y-%m', created_at)
            ORDER BY month
        """

        return db.fetch_all(query)
