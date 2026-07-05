"""
Database Connection Module
Handles SQLite database connection and initialization
"""

import sqlite3
import os
from .schema import CREATE_TABLES, CREATE_INDEXES, PRAGMA_FOREIGN_KEYS


class Database:
    """Database connection manager for SQLite"""

    _instance = None
    _connection = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self.db_path = self._get_db_path()
        self._initialized = False

    def _get_db_path(self):
        """Get the database file path"""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(current_dir, 'inventory.db')

    def get_connection(self):
        """Get database connection with foreign keys enabled"""
        if self._connection is None:
            self._connection = sqlite3.connect(
                self.db_path,
                timeout=30.0,
                check_same_thread=False
            )
            self._connection.row_factory = sqlite3.Row
            # Enable foreign keys
            self._connection.execute(PRAGMA_FOREIGN_KEYS)
        return self._connection

    def initialize_database(self):
        """Create all tables and indexes if they don't exist"""
        if self._initialized:
            return False

        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            # Create all tables
            for table_sql in CREATE_TABLES:
                cursor.execute(table_sql)

            # Create all indexes
            for index_sql in CREATE_INDEXES:
                cursor.execute(index_sql)

            conn.commit()
            self._initialized = True
            return True
        except sqlite3.Error as e:
            conn.rollback()
            raise Exception(f"Database initialization failed: {e}")

    def execute(self, query, params=None):
        """Execute a query and return cursor"""
        conn = self.get_connection()
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        return cursor

    def execute_many(self, query, params_list):
        """Execute multiple queries"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.executemany(query, params_list)
        return cursor

    def fetch_one(self, query, params=None):
        """Execute query and fetch one result"""
        cursor = self.execute(query, params)
        return cursor.fetchone()

    def fetch_all(self, query, params=None):
        """Execute query and fetch all results"""
        cursor = self.execute(query, params)
        return cursor.fetchall()

    def commit(self):
        """Commit current transaction"""
        self.get_connection().commit()

    def rollback(self):
        """Rollback current transaction"""
        self.get_connection().rollback()

    def begin_transaction(self):
        """Begin a transaction"""
        self.execute("BEGIN TRANSACTION")

    def close(self):
        """Close database connection"""
        if self._connection:
            self._connection.close()
            self._connection = None

    def is_database_empty(self):
        """Check if database has any data"""
        result = self.fetch_one("SELECT COUNT(*) as count FROM users")
        return result['count'] == 0 if result else True


# Singleton instance
db = Database()
