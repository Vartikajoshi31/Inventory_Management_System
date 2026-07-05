"""
Validators Module
Contains validation functions for user input
"""

import re
from datetime import datetime


def validate_required(value, field_name):
    """Validate that a required field is not empty"""
    if value is None or (isinstance(value, str) and value.strip() == ''):
        return f"{field_name} is required"
    return None


def validate_positive_number(value, field_name):
    """Validate that a number is positive"""
    try:
        num = float(value)
        if num < 0:
            return f"{field_name} must be a positive number"
        return None
    except (ValueError, TypeError):
        return f"{field_name} must be a valid number"


def validate_positive_integer(value, field_name):
    """Validate that a value is a positive integer"""
    try:
        num = int(value)
        if num < 0:
            return f"{field_name} must be a non-negative integer"
        return None
    except (ValueError, TypeError):
        return f"{field_name} must be a valid integer"


def validate_greater_than_zero(value, field_name):
    """Validate that a number is greater than zero"""
    try:
        num = float(value)
        if num <= 0:
            return f"{field_name} must be greater than zero"
        return None
    except (ValueError, TypeError):
        return f"{field_name} must be a valid number"


def validate_email(email):
    """Validate email format"""
    if not email:
        return None
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return "Invalid email format"
    return None


def validate_phone(phone):
    """Validate phone number format"""
    if not phone:
        return None
    # Remove common separators
    cleaned = re.sub(r'[\s\-\(\)\.]', '', phone)
    if not cleaned.isdigit():
        return "Phone number must contain only digits"
    if len(cleaned) < 10:
        return "Phone number must be at least 10 digits"
    return None


def validate_sku(sku):
    """Validate SKU format"""
    if not sku:
        return "SKU is required"
    if len(sku) < 3:
        return "SKU must be at least 3 characters"
    if len(sku) > 50:
        return "SKU must not exceed 50 characters"
    if not re.match(r'^[A-Za-z0-9\-_]+$', sku):
        return "SKU can only contain letters, numbers, hyphens, and underscores"
    return None


def validate_username(username):
    """Validate username format"""
    if not username:
        return "Username is required"
    if len(username) < 3:
        return "Username must be at least 3 characters"
    if len(username) > 50:
        return "Username must not exceed 50 characters"
    if not re.match(r'^[A-Za-z0-9_]+$', username):
        return "Username can only contain letters, numbers, and underscores"
    return None


def validate_password(password):
    """Validate password strength"""
    if not password:
        return "Password is required"
    if len(password) < 6:
        return "Password must be at least 6 characters"
    if len(password) > 100:
        return "Password must not exceed 100 characters"
    return None


def validate_price(price, field_name="Price"):
    """Validate price value"""
    try:
        price_val = float(price)
        if price_val < 0:
            return f"{field_name} cannot be negative"
        if price_val > 999999999.99:
            return f"{field_name} is too large"
        return None
    except (ValueError, TypeError):
        return f"{field_name} must be a valid number"


def validate_date(date_str, field_name="Date"):
    """Validate date format"""
    if not date_str:
        return None
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return None
    except ValueError:
        try:
            datetime.strptime(date_str, '%d/%m/%Y')
            return None
        except ValueError:
            return f"{field_name} must be in YYYY-MM-DD or DD/MM/YYYY format"


def validate_quantity_not_exceeding_stock(quantity, available_stock):
    """Validate that quantity doesn't exceed available stock"""
    try:
        qty = int(quantity)
        if qty > available_stock:
            return f"Quantity cannot exceed available stock ({available_stock})"
        return None
    except (ValueError, TypeError):
        return "Quantity must be a valid integer"


def validate_stock_levels(min_level, max_level):
    """Validate stock level relationship"""
    try:
        min_val = int(min_level) if min_level else 0
        max_val = int(max_level) if max_level else 100

        if min_val < 0:
            return "Minimum stock level cannot be negative"
        if max_val < 0:
            return "Maximum stock level cannot be negative"
        if min_val > max_val:
            return "Minimum stock level cannot exceed maximum stock level"
        return None
    except (ValueError, TypeError):
        return "Stock levels must be valid integers"


def validate_name(name, field_name="Name"):
    """Validate name format"""
    if not name or not name.strip():
        return f"{field_name} is required"
    if len(name.strip()) < 2:
        return f"{field_name} must be at least 2 characters"
    if len(name.strip()) > 100:
        return f"{field_name} must not exceed 100 characters"
    return None


def validate_employee_code(code):
    """Validate employee code"""
    if not code:
        return "Employee code is required"
    if len(code) < 3:
        return "Employee code must be at least 3 characters"
    if len(code) > 20:
        return "Employee code must not exceed 20 characters"
    if not re.match(r'^[A-Za-z0-9\-]+$', code):
        return "Employee code can only contain letters, numbers, and hyphens"
    return None


def validate_form(fields):
    """Validate multiple fields at once
    fields is a list of tuples: (value, validator_function, field_name)
    Returns list of errors or empty list if valid
    """
    errors = []
    for value, validator, field_name in fields:
        if callable(validator):
            error = validator(value, field_name) if 'field_name' in str(validator.__code__.co_varnames) else validator(value)
            if error:
                errors.append(error)
    return errors


def sanitize_string(value):
    """Sanitize string input by trimming whitespace"""
    if value and isinstance(value, str):
        return value.strip()
    return value


def is_valid_selection(selected_item):
    """Check if a selection is valid (not None and not empty)"""
    return selected_item is not None and selected_item != ''
