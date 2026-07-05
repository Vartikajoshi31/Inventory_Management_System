"""
Inventory Management System
Main Entry Point

A complete desktop-based Inventory Management System built with:
- Python
- Tkinter/Ttk for GUI
- SQLite for database
- Matplotlib for charts (optional)

Author: Final Year B.Tech Project
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.database import db
from database.sample_data import SampleDataSeeder
from ui.login import LoginWindow
from ui.main_app import MainApplication


def initialize_database():
    """Initialize the database and seed sample data"""
    print("Initializing database...")
    db.initialize_database()
    print("Checking for existing data...")

    # Seed sample data if database is empty
    if db.is_database_empty():
        print("Seeding sample data...")
        SampleDataSeeder.seed_all()
        print("Sample data loaded successfully!")
    else:
        print("Database already contains data.")


def load_main_app(user):
    """Load the main application after successful login"""
    app = MainApplication(user)
    app.run()


def main():
    """Main entry point"""
    print("=" * 60)
    print("  INVENTORY MANAGEMENT SYSTEM")
    print("=" * 60)

    # Initialize database
    try:
        initialize_database()
    except Exception as e:
        print(f"Error initializing database: {e}")
        return

    # Start with login window
    print("\nStarting application...")
    print("\nDefault Credentials:")
    print("  Admin:    username: admin    password: admin123")
    print("  Employee: username: employee password: emp123")
    print("-" * 60)

    # Create and show login window
    login = LoginWindow(on_login_success=load_main_app)
    login.show()


if __name__ == "__main__":
    main()
