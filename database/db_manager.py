import sqlite3
import os
from config import DB_PATH

class DBManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.conn = None
        self.cursor = None

    def connect(self):
        """Connect to the SQLite database."""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.cursor = self.conn.cursor()
            return True
        except sqlite3.Error as e:
            print(f"Database connection error: {e}")
            return False

    def close(self):
        """Close the database connection."""
        if self.conn:
            self.conn.close()

    def initialize_database(self):
        """Create tables if they don't exist."""
        if not self.connect():
            return False

        try:
            # Users Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'operator',
                    is_active BOOLEAN DEFAULT 1
                )
            ''')

            # Customers Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    address TEXT,
                    contact TEXT
                )
            ''')

            # Vehicles Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS vehicles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vehicle_number TEXT UNIQUE NOT NULL,
                    vehicle_type TEXT,
                    tare_weight REAL DEFAULT 0.0
                )
            ''')

            # Materials Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS materials (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price REAL DEFAULT 0.0
                )
            ''')

            # Weighments Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS weighments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticket_no INTEGER,
                    vehicle_no TEXT NOT NULL,
                    customer_name TEXT,
                    material_name TEXT,
                    first_weight REAL,
                    first_weight_time TIMESTAMP,
                    second_weight REAL,
                    second_weight_time TIMESTAMP,
                    net_weight REAL,
                    status TEXT DEFAULT 'Pending',
                    operator_name TEXT,
                    is_manual BOOLEAN DEFAULT 0,
                    amount REAL DEFAULT 0.0
                )
            ''')

            # Migration: Check if amount column exists in weighments (for existing DBs)
            self.cursor.execute("PRAGMA table_info(weighments)")
            columns_info = self.cursor.fetchall()
            columns = [info[1] for info in columns_info]
            
            # Check if ticket_no is unique. PRAGMA index_list might show it if it's an index, 
            # or PRAGMA table_info might shows pk, but sqlite doesn't easily show unique constraints via pragma table_info other than through index list.
            # Easiest way to fix "UNIQUE constraint" on existing table is to recreate it or drop the index if it's named.
            # Since 'ticket_no INTEGER UNIQUE' creates an implicit index.
            
            # For simplicity in this offline app, we can check if the migration flag is needed or just attempt to drop index.
            # But 'INTEGER UNIQUE' in CREATE TABLE creates an auto-index which cannot be dropped with DROP INDEX.
            # We must recreate the table.
            
            # Check if we need to migrate (simple heuristic: try to insert duplicate ticket_no? No, risky).
            # Better: Check schema SQL from sqlite_master
            self.cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='weighments'")
            create_sql = self.cursor.fetchone()
            
            should_migrate = False
            if create_sql:
                sql = create_sql[0]
                # Check for various formats of unique constraint
                if 'ticket_no INTEGER UNIQUE' in sql or 'ticket_no" INTEGER UNIQUE' in sql or 'UNIQUE(ticket_no)' in sql:
                    should_migrate = True
            
            # Double check via index list for implicit unique index
            if not should_migrate:
                self.cursor.execute("PRAGMA index_list(weighments)")
                indices = self.cursor.fetchall()
                for idx in indices:
                    # idx: (seq, name, unique, origin, partial)
                    if idx[2] == 1: # Unique
                        self.cursor.execute(f"PRAGMA index_info({idx[1]})")
                        cols = self.cursor.fetchall()
                        # cols: (seqno, cid, name)
                        if len(cols) == 1 and cols[0][2] == 'ticket_no':
                            should_migrate = True
                            print(f"Found unique index {idx[1]} on ticket_no. Migrating...")
                            break

            if should_migrate:
                print("Migrating: Removing UNIQUE constraint from ticket_no...")
                
                # 1. Rename old table
                self.cursor.execute("ALTER TABLE weighments RENAME TO weighments_old")
                
                # 2. Create new table (without UNIQUE)
                self.cursor.execute('''
                    CREATE TABLE weighments (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        ticket_no INTEGER,
                        vehicle_no TEXT NOT NULL,
                        customer_name TEXT,
                        material_name TEXT,
                        first_weight REAL,
                        first_weight_time TIMESTAMP,
                        second_weight REAL,
                        second_weight_time TIMESTAMP,
                        net_weight REAL,
                        status TEXT DEFAULT 'Pending',
                        operator_name TEXT,
                        is_manual BOOLEAN DEFAULT 0,
                        amount REAL DEFAULT 0.0,
                        parent_ticket_no INTEGER DEFAULT NULL
                    )
                ''')
                
                # 3. Copy data
                columns_to_copy = [c for c in columns if c in ['id', 'ticket_no', 'vehicle_no', 'customer_name', 'material_name', 'first_weight', 'first_weight_time', 'second_weight', 'second_weight_time', 'net_weight', 'status', 'operator_name', 'is_manual', 'amount', 'parent_ticket_no']]
                if columns_to_copy:
                    col_str = ", ".join(columns_to_copy)
                    self.cursor.execute(f"INSERT INTO weighments ({col_str}) SELECT {col_str} FROM weighments_old")
                
                # 4. Drop old table
                self.cursor.execute("DROP TABLE weighments_old")

            if 'amount' not in columns:
                print("Migrating: Adding amount column to weighments table...")
                self.cursor.execute("ALTER TABLE weighments ADD COLUMN amount REAL DEFAULT 0.0")
            
            # Migration: Check if parent_ticket_no column exists
            # Re-fetch columns for new/existing table
            self.cursor.execute("PRAGMA table_info(weighments)")
            columns = [info[1] for info in self.cursor.fetchall()]
            
            if 'parent_ticket_no' not in columns:
                print("Migrating: Adding parent_ticket_no column to weighments table...")
                self.cursor.execute("ALTER TABLE weighments ADD COLUMN parent_ticket_no INTEGER DEFAULT NULL")

            # Settings Table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            ''')

            # Create default admin user if not exists
            self.cursor.execute("SELECT count(*) FROM users")
            if self.cursor.fetchone()[0] == 0:
                # Default password 'admin' (should be hashed in production, but simple for now as placeholder)
                # In a real app, use bcrypt or similar. For this task, I'll store plain text or simple hash?
                # The prompt asks for "clean, modular code". I should probably use a simple hash at least.
                # I'll use a placeholder hash for 'admin' for now.
                # Let's just insert a default admin.
                self.cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                                    ('admin', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'admin')) # sha256 for 'admin'

            # Create default operator user if not exists
            self.cursor.execute("SELECT count(*) FROM users WHERE username = 'user'")
            if self.cursor.fetchone()[0] == 0:
                self.cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                                    ('user', '04f8996da763b7a969b1028ee3007569eaf3a635486ddab211d512c85b9df8fb', 'operator')) # sha256 for 'user'

            self.conn.commit()
            print("Database initialized successfully.")
            return True
        except sqlite3.Error as e:
            print(f"Database initialization error: {e}")
            return False
        finally:
            self.close()

if __name__ == "__main__":
    db = DBManager()
    db.initialize_database()
