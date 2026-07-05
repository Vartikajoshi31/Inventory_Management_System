"""
Database Schema Module
Contains all SQL table definitions and indexes for the Inventory Management System
"""

# Enable foreign keys
PRAGMA_FOREIGN_KEYS = "PRAGMA foreign_keys = ON;"

# Users table - for authentication
CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('Admin', 'Employee')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

# Employees table
CREATE_EMPLOYEES_TABLE = """
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_code TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE,
    phone TEXT,
    department TEXT,
    designation TEXT,
    joining_date DATE,
    status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Inactive')),
    user_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE SET NULL
);
"""

# Categories table
CREATE_CATEGORIES_TABLE = """
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

# Suppliers table
CREATE_SUPPLIERS_TABLE = """
CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    contact_person TEXT,
    email TEXT,
    phone TEXT,
    address TEXT,
    city TEXT,
    status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Inactive')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

# Products table
CREATE_PRODUCTS_TABLE = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    category_id INTEGER,
    supplier_id INTEGER,
    purchase_price REAL NOT NULL CHECK(purchase_price >= 0),
    selling_price REAL NOT NULL CHECK(selling_price >= 0),
    quantity INTEGER DEFAULT 0 CHECK(quantity >= 0),
    min_stock_level INTEGER DEFAULT 5 CHECK(min_stock_level >= 0),
    max_stock_level INTEGER DEFAULT 100 CHECK(max_stock_level >= 0),
    unit TEXT DEFAULT 'pcs',
    location TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(category_id) REFERENCES categories(id) ON DELETE SET NULL,
    FOREIGN KEY(supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL
);
"""

# Stock transactions table
CREATE_STOCK_TRANSACTIONS_TABLE = """
CREATE TABLE IF NOT EXISTS stock_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    transaction_type TEXT NOT NULL CHECK(transaction_type IN (
        'STOCK_IN', 'STOCK_OUT', 'ADJUSTMENT', 'DAMAGED',
        'EXPIRED', 'RETURN_TO_SUPPLIER', 'SALE', 'INTERNAL_USE'
    )),
    quantity INTEGER NOT NULL,
    previous_quantity INTEGER NOT NULL,
    new_quantity INTEGER NOT NULL,
    employee_id INTEGER,
    supplier_id INTEGER,
    reference_number TEXT,
    invoice_number TEXT,
    notes TEXT,
    transaction_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE,
    FOREIGN KEY(employee_id) REFERENCES employees(id) ON DELETE SET NULL,
    FOREIGN KEY(supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL
);
"""

# Activity logs table
CREATE_ACTIVITY_LOGS_TABLE = """
CREATE TABLE IF NOT EXISTS activity_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,
    entity_type TEXT,
    entity_id INTEGER,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE SET NULL
);
"""

# Index creation queries
CREATE_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);",
    "CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);",
    "CREATE INDEX IF NOT EXISTS idx_products_sku ON products(sku);",
    "CREATE INDEX IF NOT EXISTS idx_products_name ON products(name);",
    "CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id);",
    "CREATE INDEX IF NOT EXISTS idx_products_supplier ON products(supplier_id);",
    "CREATE INDEX IF NOT EXISTS idx_products_quantity ON products(quantity);",
    "CREATE INDEX IF NOT EXISTS idx_transactions_product ON stock_transactions(product_id);",
    "CREATE INDEX IF NOT EXISTS idx_transactions_type ON stock_transactions(transaction_type);",
    "CREATE INDEX IF NOT EXISTS idx_transactions_date ON stock_transactions(transaction_date);",
    "CREATE INDEX IF NOT EXISTS idx_transactions_employee ON stock_transactions(employee_id);",
    "CREATE INDEX IF NOT EXISTS idx_employees_code ON employees(employee_code);",
    "CREATE INDEX IF NOT EXISTS idx_employees_email ON employees(email);",
    "CREATE INDEX IF NOT EXISTS idx_suppliers_name ON suppliers(company_name);",
    "CREATE INDEX IF NOT EXISTS idx_categories_name ON categories(name);",
    "CREATE INDEX IF NOT EXISTS idx_activity_user ON activity_logs(user_id);",
    "CREATE INDEX IF NOT EXISTS idx_activity_date ON activity_logs(created_at);",
]

# All table creation queries
CREATE_TABLES = [
    CREATE_USERS_TABLE,
    CREATE_EMPLOYEES_TABLE,
    CREATE_CATEGORIES_TABLE,
    CREATE_SUPPLIERS_TABLE,
    CREATE_PRODUCTS_TABLE,
    CREATE_STOCK_TRANSACTIONS_TABLE,
    CREATE_ACTIVITY_LOGS_TABLE,
]
