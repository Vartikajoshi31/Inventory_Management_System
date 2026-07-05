"""
Sample Data Seeding Module
Populates database with realistic sample data for testing
"""

import sys
sys.path.insert(0, '..')
from database.database import db
from services.auth_service import AuthService
from datetime import datetime, timedelta
import random


class SampleDataSeeder:
    """Seeds the database with sample data"""

    @staticmethod
    def seed_all():
        """Seed all sample data"""
        try:
            # Check if data already exists
            result = db.fetch_one("SELECT COUNT(*) as count FROM users")
            if result and result['count'] > 0:
                return False  # Data already seeded

            # Seed in order due to foreign keys
            SampleDataSeeder.seed_users()
            SampleDataSeeder.seed_categories()
            SampleDataSeeder.seed_suppliers()
            SampleDataSeeder.seed_employees()
            SampleDataSeeder.seed_products()
            SampleDataSeeder.seed_transactions()

            return True
        except Exception as e:
            print(f"Error seeding data: {e}")
            return False

    @staticmethod
    def seed_users():
        """Seed sample users"""
        users = [
            ('admin', 'admin@company.com', 'admin123', 'Admin'),
            ('employee', 'employee@company.com', 'emp123', 'Employee'),
        ]

        for username, email, password, role in users:
            password_hash = AuthService.hash_password(password)
            db.execute("""
                INSERT INTO users (username, email, password_hash, role)
                VALUES (?, ?, ?, ?)
            """, (username, email, password_hash, role))

        db.commit()

    @staticmethod
    def seed_categories():
        """Seed sample categories"""
        categories = [
            ('Electronics', 'Electronic devices and accessories'),
            ('Computer Accessories', 'Computer peripherals and add-ons'),
            ('Office Supplies', 'General office consumables'),
            ('Furniture', 'Office and warehouse furniture'),
            ('Networking Equipment', 'Network infrastructure devices'),
            ('Stationery', 'Writing and printing supplies'),
            ('Storage Devices', 'Data storage solutions'),
            ('General Equipment', 'Miscellaneous equipment'),
        ]

        for name, description in categories:
            db.execute("""
                INSERT INTO categories (name, description)
                VALUES (?, ?)
            """, (name, description))

        db.commit()

    @staticmethod
    def seed_suppliers():
        """Seed sample suppliers"""
        suppliers = [
            ('TechSupply Corp', 'John Smith', 'sales@techsupply.com', '555-0101', '100 Tech Lane', 'San Francisco', 'Active'),
            ('Office Solutions', 'Mary Johnson', 'info@officesolutions.com', '555-0102', '200 Office Park', 'Los Angeles', 'Active'),
            ('Global Imports', 'Robert Chen', 'contact@globalimports.com', '555-0103', '300 Import Way', 'Seattle', 'Active'),
            ('Quality Parts Inc', 'Sarah Williams', 'orders@qualityparts.com', '555-0104', '400 Quality Blvd', 'Austin', 'Active'),
            ('Digital World', 'Michael Brown', 'sales@digitalworld.com', '555-0105', '500 Digital Drive', 'Miami', 'Active'),
            ('Fast Ship Logistics', 'Jennifer Davis', 'info@fastship.com', '555-0106', '600 Logistics Ave', 'Denver', 'Active'),
            ('ElectroMart', 'David Wilson', 'orders@electromart.com', '555-0107', '700 Electro Street', 'Phoenix', 'Active'),
            ('Supply Depot', 'Lisa Anderson', 'contact@supplydepot.com', '555-0108', '800 Depot Road', 'Portland', 'Active'),
            ('Tech Wholesale', 'James Taylor', 'sales@techwholesale.com', '555-0109', '900 Wholesale Way', 'Boston', 'Active'),
            ('Premier Supplies', 'Emily Martinez', 'info@premiersupplies.com', '555-0110', '1000 Premier Plaza', 'Chicago', 'Active'),
        ]

        for company, contact, email, phone, address, city, status in suppliers:
            db.execute("""
                INSERT INTO suppliers (company_name, contact_person, email, phone, address, city, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (company, contact, email, phone, address, city, status))

        db.commit()

    @staticmethod
    def seed_employees():
        """Seed sample employees"""
        # Get user IDs
        admin_user = db.fetch_one("SELECT id FROM users WHERE username = 'admin'")
        emp_user = db.fetch_one("SELECT id FROM users WHERE username = 'employee'")

        employees = [
            ('EMP-ADM-001', 'Administrator User', 'admin@company.com', '555-1001', 'Administration', 'Manager', '2018-01-15', 'Active', admin_user['id'] if admin_user else None),
            ('EMP-IT-001', 'Employee User', 'employee@company.com', '555-1002', 'Warehouse', 'Staff', '2020-06-01', 'Active', emp_user['id'] if emp_user else None),
            ('EMP-IT-002', 'Alice Johnson', 'alice@company.com', '555-1003', 'IT', 'Technician', '2019-03-20', 'Active', None),
            ('EMP-SAL-001', 'Bob Williams', 'bob@company.com', '555-1004', 'Sales', 'Representative', '2020-01-10', 'Active', None),
            ('EMP-WH-001', 'Carol Davis', 'carol@company.com', '555-1005', 'Warehouse', 'Supervisor', '2019-07-15', 'Active', None),
            ('EMP-Ops-001', 'David Miller', 'david@company.com', '555-1006', 'Operations', 'Manager', '2018-05-01', 'Active', None),
            ('EMP-HR-001', 'Eva Brown', 'eva@company.com', '555-1007', 'HR', 'Specialist', '2021-02-10', 'Active', None),
            ('EMP-SAL-002', 'Frank Wilson', 'frank@company.com', '555-1008', 'Sales', 'Representative', '2022-01-05', 'Active', None),
        ]

        for code, name, email, phone, dept, desig, joining, status, user_id in employees:
            db.execute("""
                INSERT INTO employees (employee_code, full_name, email, phone, department, designation, joining_date, status, user_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (code, name, email, phone, dept, desig, joining, status, user_id))

        db.commit()

    @staticmethod
    def seed_products():
        """Seed sample products"""
        # Get category and supplier IDs
        categories = db.fetch_all("SELECT id, name FROM categories")
        suppliers = db.fetch_all("SELECT id FROM suppliers WHERE status = 'Active'")
        cat_map = {c['name']: c['id'] for c in categories}
        supplier_ids = [s['id'] for s in suppliers]

        products = [
            # Electronics - some with low stock
            ('ELEC-001', 'Wireless Mouse', 'Ergonomic wireless mouse with USB receiver', 'Electronics', 25.00, 45.00, 45, 10, 100, 'pcs', 'Shelf A1'),
            ('ELEC-002', 'Mechanical Keyboard', 'RGB mechanical gaming keyboard', 'Electronics', 65.00, 120.00, 8, 10, 50, 'pcs', 'Shelf A2'),  # Low stock
            ('ELEC-003', 'USB-C Hub', '7-in-1 USB-C hub with HDMI', 'Electronics', 35.00, 65.00, 30, 10, 80, 'pcs', 'Shelf A3'),
            ('ELEC-004', 'Wireless Headphones', 'Bluetooth headphones with noise cancellation', 'Electronics', 55.00, 99.00, 0, 5, 30, 'pcs', 'Shelf A4'),  # Out of stock
            ('ELEC-005', 'Webcam HD', '1080p HD webcam with microphone', 'Electronics', 30.00, 55.00, 22, 10, 50, 'pcs', 'Shelf A5'),

            # Computer Accessories
            ('COMP-001', 'External SSD 500GB', 'Portable SSD USB 3.0', 'Computer Accessories', 70.00, 130.00, 15, 5, 40, 'pcs', 'Shelf B1'),
            ('COMP-002', 'Laptop Stand', 'Adjustable aluminum laptop stand', 'Computer Accessories', 25.00, 50.00, 35, 10, 60, 'pcs', 'Shelf B2'),
            ('COMP-003', 'Monitor Arm', 'Dual monitor mounting arm', 'Computer Accessories', 45.00, 85.00, 12, 5, 30, 'pcs', 'Shelf B3'),
            ('COMP-004', 'Cable Management Kit', 'Cable organizer set', 'Computer Accessories', 8.00, 20.00, 5, 10, 100, 'sets', 'Shelf B4'),  # Low stock
            ('COMP-005', 'HDMI Cable 6ft', 'High-speed HDMI cable', 'Computer Accessories', 5.00, 12.00, 50, 20, 200, 'pcs', 'Shelf B5'),

            # Office Supplies
            ('OFF-001', 'Printer Paper A4', '500 sheets premium paper', 'Office Supplies', 4.00, 8.00, 25, 50, 500, 'reams', 'Shelf C1'),
            ('OFF-002', ' Ink Cartridge Black', 'Universal black ink cartridge', 'Office Supplies', 15.00, 28.00, 18, 10, 50, 'pcs', 'Shelf C2'),
            ('OFF-003', 'Whiteboard Markers', 'Set of 8 dry erase markers', 'Office Supplies', 6.00, 12.00, 40, 20, 100, 'sets', 'Shelf C3'),
            ('OFF-004', 'Desk Organizer', 'Multi-compartment desk organizer', 'Office Supplies', 12.00, 25.00, 20, 10, 50, 'pcs', 'Shelf C4'),
            ('OFF-005', 'Stapler Heavy Duty', 'Heavy duty stapler with 1000 staples', 'Office Supplies', 10.00, 22.00, 15, 5, 30, 'pcs', 'Shelf C5'),

            # Furniture
            ('FURN-001', 'Office Chair', 'Ergonomic office chair with lumbar support', 'Furniture', 150.00, 300.00, 10, 5, 25, 'pcs', 'Warehouse A'),
            ('FURN-002', 'Standing Desk', 'Electric height adjustable desk', 'Furniture', 250.00, 450.00, 5, 3, 15, 'pcs', 'Warehouse A'),  # Low stock
            ('FURN-003', 'Filing Cabinet', '4-drawer metal filing cabinet', 'Furniture', 120.00, 220.00, 8, 5, 20, 'pcs', 'Warehouse B'),
            ('FURN-004', 'Bookshelf', '5-tier wooden bookshelf', 'Furniture', 80.00, 150.00, 0, 3, 15, 'pcs', 'Warehouse B'),  # Out of stock
            ('FURN-005', 'Desk Lamp LED', 'Adjustable LED desk lamp', 'Furniture', 22.00, 40.00, 30, 10, 50, 'pcs', 'Shelf D1'),

            # Networking Equipment
            ('NET-001', 'Wi-Fi Router', 'Dual-band wireless router', 'Networking Equipment', 45.00, 80.00, 18, 10, 40, 'pcs', 'Shelf D2'),
            ('NET-002', 'Ethernet Cable Cat6', '50ft Cat6 ethernet cable', 'Networking Equipment', 12.00, 25.00, 35, 15, 100, 'pcs', 'Shelf D3'),
            ('NET-003', 'Network Switch 8-Port', 'Gigabit network switch', 'Networking Equipment', 28.00, 55.00, 12, 8, 30, 'pcs', 'Shelf D4'),
            ('NET-004', 'Wireless Access Point', 'Enterprise WiFi access point', 'Networking Equipment', 65.00, 120.00, 0, 5, 20, 'pcs', 'Shelf D5'),  # Out of stock
            ('NET-005', 'Patch Panel', '24-port patch panel', 'Networking Equipment', 35.00, 65.00, 8, 5, 25, 'pcs', 'Shelf D6'),

            # Stationery
            ('STAT-001', 'Pen Set Premium', 'Set of 12 premium ballpoint pens', 'Stationery', 5.00, 12.00, 60, 30, 200, 'sets', 'Shelf E1'),
            ('STAT-002', 'Notebook Set', 'Pack of 3 A5 notebooks', 'Stationery', 8.00, 18.00, 45, 20, 100, 'sets', 'Shelf E2'),
            ('STAT-003', 'Sticky Notes Pack', '100 sheets neon sticky notes', 'Stationery', 3.00, 8.00, 80, 40, 200, 'packs', 'Shelf E3'),
            ('STAT-004', ' highlighter Set', 'Set of 6 fluorescent highlighters', 'Stationery', 4.00, 10.00, 55, 25, 150, 'sets', 'Shelf E4'),
            ('STAT-005', 'Correction Fluid', 'White correction fluid pack of 3', 'Stationery', 2.50, 6.00, 3, 10, 80, 'packs', 'Shelf E5'),  # Low stock

            # Storage Devices
            ('STR-001', 'USB Flash Drive 32GB', 'USB 3.0 flash drive', 'Storage Devices', 8.00, 18.00, 50, 20, 100, 'pcs', 'Shelf F1'),
            ('STR-002', 'Memory Card 64GB', 'Micro SD card with adapter', 'Storage Devices', 10.00, 22.00, 40, 15, 80, 'pcs', 'Shelf F2'),
            ('STR-003', 'External HDD 1TB', 'USB 3.0 external hard drive', 'Storage Devices', 50.00, 95.00, 18, 8, 30, 'pcs', 'Shelf F3'),
            ('STR-004', 'USB Flash Drive 64GB', 'USB 3.0 flash drive 64GB', 'Storage Devices', 12.00, 28.00, 35, 15, 60, 'pcs', 'Shelf F4'),
            ('STR-005', 'SSD Enclosure', 'External SSD enclosure USB-C', 'Storage Devices', 15.00, 35.00, 7, 5, 25, 'pcs', 'Shelf F5'),  # Low stock

            # General Equipment
            ('GEN-001', 'Power Strip', '6-outlet power strip with surge protection', 'General Equipment', 12.00, 25.00, 25, 10, 50, 'pcs', 'Shelf G1'),
            ('GEN-002', 'Extension Cord 10ft', 'Heavy duty extension cord', 'General Equipment', 8.00, 18.00, 30, 15, 60, 'pcs', 'Shelf G2'),
            ('GEN-003', 'Batteries AA Pack', 'Pack of 12 AA batteries', 'General Equipment', 6.00, 14.00, 40, 20, 100, 'packs', 'Shelf G3'),
            ('GEN-004', 'Tool Kit Basic', '20-piece basic tool kit', 'General Equipment', 25.00, 50.00, 12, 5, 25, 'sets', 'Shelf G4'),
            ('GEN-005', 'Cleaning Supplies', 'Electronics cleaning kit', 'General Equipment', 10.00, 22.00, 18, 10, 40, 'kits', 'Shelf G5'),
        ]

        for sku, name, desc, category, purchase, selling, qty, min_stock, max_stock, unit, location in products:
            cat_id = cat_map.get(category)
            supplier_id = random.choice(supplier_ids) if supplier_ids else None

            db.execute("""
                INSERT INTO products (sku, name, description, category_id, supplier_id,
                    purchase_price, selling_price, quantity, min_stock_level, max_stock_level, unit, location)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (sku, name, desc, cat_id, supplier_id, purchase, selling, qty, min_stock, max_stock, unit, location))

        db.commit()

    @staticmethod
    def seed_transactions():
        """Seed sample transactions for recent activity"""
        # Get product IDs - convert to list of dicts for mutability
        products = [dict(p) for p in db.fetch_all("SELECT id, quantity FROM products")]
        employees = db.fetch_all("SELECT id FROM employees WHERE status = 'Active'")
        suppliers = db.fetch_all("SELECT id FROM suppliers WHERE status = 'Active'")

        if not products:
            return

        product_ids = [p['id'] for p in products]
        employee_ids = [e['id'] for e in employees] if employees else [None]
        supplier_ids = [s['id'] for s in suppliers] if suppliers else [None]

        # Generate transactions for the past 30 days
        trans_types = ['STOCK_IN', 'STOCK_OUT', 'SALE', 'ADJUSTMENT', 'DAMAGED']

        # Create about 80 transactions
        for i in range(80):
            days_ago = random.randint(0, 30)
            trans_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')

            product_id = random.choice(product_ids)
            trans_type = random.choices(
                trans_types,
                weights=[30, 25, 25, 10, 10]  # More stock in
            )[0]

            product = next((p for p in products if p['id'] == product_id), None)
            if not product:
                continue

            prev_qty = product['quantity']

            if trans_type == 'STOCK_IN':
                qty = random.randint(10, 50)
                new_qty = prev_qty + qty
                product['quantity'] = new_qty  # Update in memory
                supplier_id = random.choice(supplier_ids)
                ref = f"PO-{random.randint(10000, 99999)}"
            else:
                max_out = max(1, prev_qty // 2) if prev_qty > 0 else 0
                qty = random.randint(1, max(5, max_out))
                qty = min(qty, prev_qty) if prev_qty > 0 else 0
                if qty == 0:
                    continue
                new_qty = prev_qty - qty
                product['quantity'] = new_qty  # Update in memory
                supplier_id = None
                ref = f"REF-{random.randint(10000, 99999)}"

            db.execute("""
                INSERT INTO stock_transactions (product_id, transaction_type, quantity,
                    previous_quantity, new_quantity, employee_id, supplier_id,
                    reference_number, transaction_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (product_id, trans_type, qty, prev_qty, new_qty,
                  random.choice(employee_ids), supplier_id, ref, trans_date))

        db.commit()


def run_seeding():
    """Run the seeding process"""
    print("Seeding sample data...")
    result = SampleDataSeeder.seed_all()
    if result:
        print("Sample data seeded successfully!")
    else:
        print("Database already contains data or seeding failed.")
    return result
