# Inventory Management System

A complete, professional, fully functional desktop-based Inventory Management System built with Python, Tkinter, and SQLite.

## Overview

This Inventory Management System is designed as a final-year B.Tech Computer Science portfolio project, demonstrating proficiency in:
- Python programming
- Object-Oriented Programming (OOP)
- GUI development using Tkinter
- Relational database design with SQLite
- SQL queries and optimization
- CRUD operations
- Database indexing
- Data validation
- Inventory tracking and management

## Features

### Authentication & Authorization
- Role-based access control (Admin/Employee)
- Secure password hashing using SHA-256
- Session management with user context

### Dashboard
- Real-time statistics overview
- Low stock and out of stock alerts
- Recent transactions display
- Interactive charts (requires matplotlib)
- Dynamic data updates

### Product Management
- Complete CRUD operations
- SKU-based product identification
- Category and supplier associations
- Stock level management (min/max)
- Stock status indicators (In Stock, Low Stock, Out of Stock)
- Search and filter functionality

### Inventory Management
- Comprehensive inventory overview
- Total inventory value calculation
- Stock status filtering
- Export to CSV functionality

### Stock Operations
- **Stock In**: Record inventory receipts with supplier and invoice tracking
- **Stock Out**: Process inventory removal with reasons tracking
- **Stock Adjustment**: Admin-only quantity corrections
- Transaction validation and stock level protection

### Category Management
- Category organization for products
- Product count and value per category
- CRUD operations with referential integrity

### Supplier Management
- Complete supplier information management
- Status tracking (Active/Inactive)
- Product association
- Contact information management

### Employee Management
- Employee records with detailed information
- User account integration
- Department and designation tracking
- Activity logging

### Transaction History
- Complete audit trail
- Multiple filter options (date, type, employee, product)
- Detailed transaction records
- CSV export capability

### Reports
- Current Stock Report
- Low Stock Report
- Out of Stock Report
- Stock Movement Report
- Inventory Valuation Report
- Category-wise Inventory
- Supplier-wise Stock
- Employee Activity Report

### Professional UI Design
- Modern, cohesive design system with consistent colors and typography
- KPI cards with status-colored indicators
- Responsive layout with proper spacing and alignment
- Color-coded status badges and row highlighting
- Hover effects on interactive elements
- Card-based layout with subtle borders and shadows
- Professional sidebar navigation with grouped sections

## Technology Stack

- **Programming Language**: Python 3.8+
- **GUI Framework**: Tkinter with ttk widgets
- **Database**: SQLite 3
- **Charts**: Matplotlib (optional)
- **Architecture**: MVC/Multi-tier architecture
- **UI Theme**: Professional design system with consistent colors, fonts, and spacing

## Database Schema

### Tables

1. **users** - Authentication and user management
2. **employees** - Employee records
3. **categories** - Product categories
4. **suppliers** - Supplier information
5. **products** - Inventory items
6. **stock_transactions** - Stock movement records
7. **activity_logs** - Audit trail

### Indexing

The following indexes are created for query optimization:

```sql
-- User lookups
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);

-- Product searches
CREATE INDEX idx_products_sku ON products(sku);
CREATE INDEX idx_products_name ON products(name);
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_products_supplier ON products(supplier_id);
CREATE INDEX idx_products_quantity ON products(quantity);

-- Transaction queries
CREATE INDEX idx_transactions_product ON stock_transactions(product_id);
CREATE INDEX idx_transactions_type ON stock_transactions(transaction_type);
CREATE INDEX idx_transactions_date ON stock_transactions(transaction_date);
CREATE INDEX idx_transactions_employee ON stock_transactions(employee_id);

-- Employee lookups
CREATE INDEX idx_employees_code ON employees(employee_code);
CREATE INDEX idx_employees_email ON employees(email);

-- Supplier queries
CREATE INDEX idx_suppliers_name ON suppliers(company_name);

-- Category queries
CREATE INDEX idx_categories_name ON categories(name);

-- Activity log queries
CREATE INDEX idx_activity_user ON activity_logs(user_id);
CREATE INDEX idx_activity_date ON activity_logs(created_at);
```

## Project Structure

```
inventory_management_system/
├── main.py                    # Main entry point
├── database/
│   ├── database.py            # Database connection and operations
│   ├── schema.py              # Table definitions and indexes
│   ├── sample_data.py         # Sample data seeding
│   └── inventory.db           # SQLite database file (auto-created)
├── models/
│   ├── user.py                # User model
│   ├── product.py             # Product model
│   ├── employee.py            # Employee model
│   ├── category.py            # Category model
│   ├── supplier.py            # Supplier model
│   └── transaction.py         # Transaction and activity log models
├── services/
│   ├── auth_service.py        # Authentication service
│   ├── inventory_service.py   # Inventory operations
│   └── report_service.py      # Report generation
├── ui/
│   ├── theme.py               # Central theme and UI components
│   ├── login.py               # Login window
│   ├── main_app.py            # Main application window
│   ├── dashboard.py           # Dashboard module
│   ├── products.py            # Product management
│   ├── inventory.py           # Inventory overview
│   ├── stock_in.py            # Stock in operations
│   ├── stock_out.py           # Stock out operations
│   ├── categories.py          # Category management
│   ├── suppliers.py           # Supplier management
│   ├── employees.py           # Employee management
│   ├── transactions.py        # Transaction history
│   └── reports.py             # Report generation
├── utils/
│   ├── validators.py          # Input validation
│   └── helpers.py             # Utility functions
├── exports/                   # Exported CSV files
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Setup Steps

1. **Clone or download the project**

```bash
cd inventory_management_system
```

2. **Create a virtual environment (recommended)**

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Run the application**

```bash
python main.py
```

The database will be automatically created and seeded with sample data on the first run.

## Default Login Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Employee | employee | emp123 |

## User Permissions

### Admin Role
- Access to all features
- Add/Edit/Delete products, categories, suppliers, employees
- Perform stock adjustments
- View all reports and transaction history
- Manage user accounts

### Employee Role
- View dashboard
- View and search products
- Perform Stock In operations
- Perform Stock Out operations
- View transaction history (read-only)
- Cannot delete records
- Cannot perform stock adjustments

## Stock Transaction Workflow

### Stock In Process

1. Select product from the list
2. Enter quantity received
3. Select supplier
4. Enter purchase price (if changed)
5. Provide invoice number and reference
6. Add notes if needed
7. Submit transaction

The system will:
- Validate the input
- Update product quantity
- Record transaction history
- Create activity log
- Update dashboard statistics

### Stock Out Process

1. Select product with available stock
2. Enter quantity to remove
3. Select reason (Sale, Damaged, Expired, Internal Use, Return to Supplier, Other)
4. Add reference number
5. Add notes if needed
6. Confirm and submit

The system will:
- Validate quantity doesn't exceed available stock
- Update product quantity
- Record transaction with reason
- Create activity log
- Update dashboard statistics

### Stock Adjustment (Admin Only)

1. Select product
2. Enter new quantity
3. Select reason (Physical Count Correction, Damaged Inventory, Lost Inventory, Data Entry Correction, Other)
4. Add notes if needed
5. Submit adjustment

The system will:
- Record previous and new quantities
- Calculate difference
- Create detailed transaction log
- Update statistics

## Data Validation

All inputs are validated before processing:

- Required field validation
- Numeric validation for prices and quantities
- Unique constraint validation (SKU, username, email)
- Stock level protection (prevents negative quantities)
- Email format validation
- Phone number validation

## Security Features

- Password hashing using SHA-256
- No plain-text password storage
- Role-based access control
- Foreign key constraints for data integrity
- Transaction rollback on errors
- SQL injection prevention through parameterized queries

## Tips for Technical Interview

### Database Design

1. **Normalization**: The database follows 3rd Normal Form (3NF) with proper separation of concerns
2. **Foreign Keys**: All relationships are properly defined with referential integrity
3. **Indexes**: Strategic indexes on frequently queried columns
4. **Constraints**: CHECK, UNIQUE, and NOT NULL constraints ensure data integrity

### OOP Concepts Used

1. **Encapsulation**: Model classes encapsulate data and operations
2. **Inheritance**: Service classes extend common functionality
3. **Single Responsibility**: Each module has a specific purpose
4. **Dependency Injection**: Database connection passed to models

### SQL Query Optimization

1. Use of JOINs instead of multiple queries
2. Parameterized queries for security and performance
3. Indexed columns in WHERE clauses
4. Aggregation functions for dashboard statistics
5. Transaction batching for stock operations

## Troubleshooting

### Application won't start
- Ensure Python 3.8+ is installed
- Check that all files are present
- Verify database directory has write permissions

### Charts don't display
- Install matplotlib: `pip install matplotlib`
- Or continue without charts (application still functional)

### Database error
- Delete `database/inventory.db` to reset
- Restart the application

## Sample Data

The system automatically seeds sample data on first run:

- 2 user accounts (admin, employee)
- 8 categories
- 10 suppliers
- 8 employees
- 40 products across all categories
- 80 stock transactions for the past 30 days

Products include examples of:
- Normal in-stock items
- Low stock items
- Out of stock items

## License

This project is created for educational purposes as a B.Tech final year project.

## Author

B.Tech Computer Science Final Year Project
