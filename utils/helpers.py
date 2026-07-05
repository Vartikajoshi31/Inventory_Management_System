"""
Helpers Module
Contains helper functions and utilities
"""

import csv
import os
from datetime import datetime

# Optional tkinter import for GUI functionality
try:
    from tkinter import messagebox
    HAS_TKINTER = True
except ImportError:
    HAS_TKINTER = False


def format_currency(amount, currency_symbol='$'):
    """Format number as currency"""
    if amount is None:
        return f"{currency_symbol}0.00"
    try:
        return f"{currency_symbol}{float(amount):,.2f}"
    except (ValueError, TypeError):
        return f"{currency_symbol}0.00"


def format_number(number):
    """Format number with thousand separators"""
    if number is None:
        return "0"
    try:
        return f"{int(number):,}"
    except (ValueError, TypeError):
        return "0"


def format_date(date_str, input_format='%Y-%m-%d', output_format='%d/%m/%Y'):
    """Format date string"""
    if not date_str:
        return ""
    try:
        date_obj = datetime.strptime(date_str, input_format)
        return date_obj.strftime(output_format)
    except ValueError:
        return date_str


def get_current_date():
    """Get current date in YYYY-MM-DD format"""
    return datetime.now().strftime('%Y-%m-%d')


def get_current_datetime():
    """Get current datetime string"""
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def generate_sku(category_prefix, sequence_number):
    """Generate SKU from category prefix and sequence number"""
    return f"{category_prefix.upper()}-{sequence_number:04d}"


def generate_employee_code(department_code, sequence_number):
    """Generate employee code"""
    return f"EMP-{department_code.upper()}-{sequence_number:03d}"


def generate_reference_number(prefix='REF'):
    """Generate a reference number"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    return f"{prefix}-{timestamp}"


def export_to_csv(data, filename, headers=None, directory='exports'):
    """Export data to CSV file"""
    try:
        if not os.path.exists(directory):
            os.makedirs(directory)

        filepath = os.path.join(directory, filename)

        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            if headers:
                writer = csv.writer(csvfile)
                writer.writerow(headers)
                for row in data:
                    if isinstance(row, dict):
                        writer.writerow([row.get(h, '') for h in headers])
                    else:
                        writer.writerow(row)
            else:
                writer = csv.writer(csvfile)
                for row in data:
                    if isinstance(row, dict):
                        writer.writerow(list(row.values()))
                    else:
                        writer.writerow(row)

        return filepath
    except Exception as e:
        raise Exception(f"Failed to export CSV: {str(e)}")


def show_success(message):
    """Show success message box"""
    if HAS_TKINTER:
        messagebox.showinfo("Success", message)
    else:
        print(f"SUCCESS: {message}")


def show_error(message):
    """Show error message box"""
    if HAS_TKINTER:
        messagebox.showerror("Error", message)
    else:
        print(f"ERROR: {message}")


def show_warning(message):
    """Show warning message box"""
    if HAS_TKINTER:
        messagebox.showwarning("Warning", message)
    else:
        print(f"WARNING: {message}")


def show_info(message):
    """Show info message box"""
    if HAS_TKINTER:
        messagebox.showinfo("Information", message)
    else:
        print(f"INFO: {message}")


def confirm_action(message, title="Confirm"):
    """Show confirmation dialog"""
    if HAS_TKINTER:
        return messagebox.askyesno(title, message)
    else:
        return input(f"{title}: {message} (y/n): ").lower() == 'y'


def calculate_reorder_quantity(current_quantity, max_stock_level):
    """Calculate suggested reorder quantity"""
    if current_quantity >= max_stock_level:
        return 0
    return max_stock_level - current_quantity


def get_stock_status(quantity, min_stock_level):
    """Determine stock status"""
    if quantity == 0:
        return 'Out of Stock', '#DC3545'
    elif quantity <= min_stock_level:
        return 'Low Stock', '#FFC107'
    else:
        return 'In Stock', '#28A745'


def truncate_string(text, max_length=50):
    """Truncate string to max length with ellipsis"""
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def clean_phone_number(phone):
    """Clean phone number by removing non-digits"""
    if not phone:
        return ""
    return ''.join(filter(str.isdigit, str(phone)))


def parse_int(value, default=0):
    """Safely parse integer value"""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def parse_float(value, default=0.0):
    """Safely parse float value"""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def get_value_or_default(value, default=''):
    """Get value or default if None or empty"""
    if value is None or (isinstance(value, str) and value.strip() == ''):
        return default
    return value


def center_window(window, width, height):
    """Center a window on screen"""
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")


def sort_treeview_column(tree, column, reverse=False):
    """Sort treeview column"""
    data = [(tree.set(item, column), item) for item in tree.get_children('')]

    # Try numeric sort first, then string sort
    try:
        data.sort(key=lambda x: float(x[0].replace(',', '').replace('$', '')), reverse=reverse)
    except ValueError:
        data.sort(key=lambda x: x[0].lower(), reverse=reverse)

    for index, (val, item) in enumerate(data):
        tree.move(item, '', index)

    tree.heading(column, command=lambda: sort_treeview_column(tree, column, not reverse))


def clear_treeview(tree):
    """Clear all items from a treeview"""
    for item in tree.get_children():
        tree.delete(item)


def populate_combobox(combobox, items, include_empty=True):
    """Populate combobox with items"""
    values = []
    if include_empty:
        values.append('')
    values.extend(items)
    combobox['values'] = values


def get_dict_rows(records):
    """Convert sqlite3.Row objects to dictionaries"""
    return [dict(record) for record in records]


def calculate_inventory_value(products):
    """Calculate total inventory value from products"""
    total = 0
    for product in products:
        if hasattr(product, 'quantity') and hasattr(product, 'purchase_price'):
            total += product.quantity * product.purchase_price
    return total


def debounce(wait):
    """Debounce decorator for rate limiting"""
    def decorator(func):
        last_called = [0]

        def wrapper(*args, **kwargs):
            import time
            now = time.time()
            if now - last_called[0] >= wait:
                func(*args, **kwargs)
                last_called[0] = now
        return wrapper
    return decorator
