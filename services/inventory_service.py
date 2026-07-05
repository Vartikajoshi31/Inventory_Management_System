"""
Inventory Service
Handles inventory operations including stock management with atomic transactions
"""

import sys
sys.path.insert(0, '..')
from database.database import db
from models.product import Product
from models.transaction import StockTransaction, ActivityLog
from utils.helpers import get_current_date, generate_reference_number


class InventoryService:
    """Service for inventory management operations"""

    STOCK_REASONS = {
        'IN': ['Purchase', 'Return', 'Transfer In', 'Inventory Correction'],
        'OUT': ['Sale', 'Damaged', 'Expired', 'Internal Use', 'Return to Supplier', 'Other'],
        'ADJUSTMENT': ['Physical Count Correction', 'Damaged Inventory', 'Lost Inventory',
                       'Data Entry Correction', 'Other']
    }

    @staticmethod
    def stock_in(product_id, quantity, supplier_id=None, purchase_price=None,
                 invoice_number=None, reference_number=None, notes=None,
                 employee_id=None, user_id=None):
        """Process stock in transaction with atomic database operations"""
        # Validate inputs
        if not product_id:
            return False, "Product must be selected"
        if not quantity or quantity <= 0:
            return False, "Quantity must be greater than zero"

        product = Product.get_by_id(product_id)
        if not product:
            return False, "Product not found"

        previous_quantity = product.quantity
        new_quantity = previous_quantity + quantity

        # Generate reference number before transaction
        transaction_date = get_current_date()
        if not reference_number:
            reference_number = generate_reference_number('IN')

        try:
            # Begin atomic transaction
            db.begin_transaction()

            # Update product quantity
            Product.update_quantity(product_id, new_quantity, auto_commit=False)

            # Update purchase price if provided
            if purchase_price is not None:
                Product.update(product_id, purchase_price=purchase_price, auto_commit=False)

            # Create transaction record
            transaction_id = StockTransaction.create(
                product_id=product_id,
                transaction_type='STOCK_IN',
                quantity=quantity,
                previous_quantity=previous_quantity,
                new_quantity=new_quantity,
                employee_id=employee_id,
                supplier_id=supplier_id,
                reference_number=reference_number,
                invoice_number=invoice_number,
                notes=notes,
                transaction_date=transaction_date,
                auto_commit=False
            )

            # Create activity log
            if user_id:
                ActivityLog.create(
                    user_id=user_id,
                    action='STOCK_IN',
                    entity_type='product',
                    entity_id=product_id,
                    description=f"Added {quantity} units of {product.name}. Invoice: {invoice_number}",
                    auto_commit=False
                )

            # Commit transaction
            db.commit()

            return True, f"Stock in successful. Added {quantity} units. New quantity: {new_quantity}"

        except Exception as e:
            # Rollback on any error
            db.rollback()
            import traceback
            traceback.print_exc()
            return False, f"Stock in failed: {str(e)}"

    @staticmethod
    def stock_out(product_id, quantity, reason='Sale', employee_id=None,
                  reference_number=None, notes=None, user_id=None):
        """Process stock out transaction with atomic database operations"""
        # Validate inputs
        if not product_id:
            return False, "Product must be selected"
        if not quantity or quantity <= 0:
            return False, "Quantity must be greater than zero"

        product = Product.get_by_id(product_id)
        if not product:
            return False, "Product not found"

        if quantity > product.quantity:
            return False, f"Cannot remove {quantity} units. Only {product.quantity} available."

        previous_quantity = product.quantity
        new_quantity = previous_quantity - quantity

        # Determine transaction type
        transaction_type = InventoryService._map_reason_to_type(reason)

        # Generate reference number before transaction
        transaction_date = get_current_date()
        if not reference_number:
            reference_number = generate_reference_number('OUT')

        try:
            # Begin atomic transaction
            db.begin_transaction()

            # Update product quantity
            Product.update_quantity(product_id, new_quantity, auto_commit=False)

            # Create transaction record
            transaction_id = StockTransaction.create(
                product_id=product_id,
                transaction_type=transaction_type,
                quantity=quantity,
                previous_quantity=previous_quantity,
                new_quantity=new_quantity,
                employee_id=employee_id,
                reference_number=reference_number,
                notes=f"Reason: {reason}. {notes or ''}",
                transaction_date=transaction_date,
                auto_commit=False
            )

            # Create activity log
            if user_id:
                ActivityLog.create(
                    user_id=user_id,
                    action='STOCK_OUT',
                    entity_type='product',
                    entity_id=product_id,
                    description=f"Removed {quantity} units of {product.name}. Reason: {reason}",
                    auto_commit=False
                )

            # Commit transaction
            db.commit()

            return True, f"Stock out successful. Removed {quantity} units. Remaining: {new_quantity}"

        except Exception as e:
            # Rollback on any error
            db.rollback()
            import traceback
            traceback.print_exc()
            return False, f"Stock out failed: {str(e)}"

    @staticmethod
    def stock_adjustment(product_id, new_quantity, reason, employee_id=None,
                         notes=None, user_id=None):
        """Process stock adjustment (admin only) with atomic database operations"""
        if not product_id:
            return False, "Product must be selected"

        product = Product.get_by_id(product_id)
        if not product:
            return False, "Product not found"

        if new_quantity < 0:
            return False, "Quantity cannot be negative"

        previous_quantity = product.quantity
        difference = new_quantity - previous_quantity

        if difference == 0:
            return False, "No change in quantity"

        # Generate reference number before transaction
        transaction_date = get_current_date()
        reference_number = generate_reference_number('ADJ')

        try:
            # Begin atomic transaction
            db.begin_transaction()

            # Update product quantity
            Product.update_quantity(product_id, new_quantity, auto_commit=False)

            # Create transaction record
            transaction_id = StockTransaction.create(
                product_id=product_id,
                transaction_type='ADJUSTMENT',
                quantity=abs(difference),
                previous_quantity=previous_quantity,
                new_quantity=new_quantity,
                employee_id=employee_id,
                reference_number=reference_number,
                notes=f"Reason: {reason}. {notes or ''}",
                transaction_date=transaction_date,
                auto_commit=False
            )

            # Create activity log
            if user_id:
                ActivityLog.create(
                    user_id=user_id,
                    action='STOCK_ADJUSTMENT',
                    entity_type='product',
                    entity_id=product_id,
                    description=f"Adjusted {product.name} from {previous_quantity} to {new_quantity}. Reason: {reason}",
                    auto_commit=False
                )

            # Commit transaction
            db.commit()

            return True, f"Stock adjustment successful. Updated from {previous_quantity} to {new_quantity}"

        except Exception as e:
            # Rollback on any error
            db.rollback()
            import traceback
            traceback.print_exc()
            return False, f"Stock adjustment failed: {str(e)}"

    @staticmethod
    def _map_reason_to_type(reason):
        """Map reason to transaction type"""
        mapping = {
            'Sale': 'SALE',
            'Damaged': 'DAMAGED',
            'Expired': 'EXPIRED',
            'Internal Use': 'INTERNAL_USE',
            'Return to Supplier': 'RETURN_TO_SUPPLIER',
            'Other': 'STOCK_OUT'
        }
        return mapping.get(reason, 'STOCK_OUT')

    @staticmethod
    def get_available_quantity(product_id):
        """Get current available quantity for product"""
        product = Product.get_by_id(product_id)
        return product.quantity if product else 0

    @staticmethod
    def get_low_stock_alerts():
        """Get products with low stock"""
        return Product.get_low_stock_products()

    @staticmethod
    def get_out_of_stock_alerts():
        """Get products out of stock"""
        return Product.get_out_of_stock_products()

    @staticmethod
    def get_reorder_suggestions():
        """Get products that need reordering with suggested quantities"""
        low_stock = Product.get_for_reorder_report()
        suggestions = []
        for item in low_stock:
            suggestion = dict(item)
            suggestion['suggested_reorder'] = item['max_stock_level'] - item['quantity']
            suggestions.append(suggestion)
        return suggestions

    @staticmethod
    def get_product_transaction_history(product_id, limit=100):
        """Get transaction history for a product"""
        return StockTransaction.get_by_product(product_id, limit)

    @staticmethod
    def cleanup_inactive_products():
        """Remove inactive products older than 1 year"""
        query = """
            DELETE FROM products
            WHERE is_active = 0
            AND updated_at < datetime('now', '-1 year')
        """
        db.execute(query)
        db.commit()
        return True

    @staticmethod
    def get_dashboard_stats():
        """Get statistics for dashboard"""
        stats = {}

        # Total products
        stats['total_products'] = Product.count()

        # Total units
        stats['total_units'] = Product.get_total_quantity()

        # Total inventory value
        stats['total_value'] = Product.get_total_value()

        # Low stock count
        stats['low_stock_count'] = Product.count_low_stock()

        # Out of stock count
        stats['out_of_stock_count'] = Product.count_out_of_stock()

        # Today's stock in
        stats['stock_in_today'] = StockTransaction.get_stock_in_today()

        # Today's stock out
        stats['stock_out_today'] = StockTransaction.get_stock_out_today()

        return dict(stats)
