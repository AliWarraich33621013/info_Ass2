"""Database layer for SecureChat.

Primary goal: attempt to use MySQL (recommended). If MySQL is not available or
credentials fail, fall back to a lightweight SQLite implementation so tests can
run in environments without a MySQL server.

Refactored by: Ali Haider (Roll No: 22i-0936)
"""
import os
import hashlib
import sqlite3
try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
    MYSQL_AVAILABLE = True
except Exception:
    MYSQL_AVAILABLE = False
    MySQLError = Exception

class DatabaseManager:
    """MySQL-backed manager. If mysql.connector is not available, connect() will fail."""

    def __init__(self, host='localhost', user='root', password='', database='securechat'):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None

    def connect(self):
        """Establish connection to MySQL database."""
        if not MYSQL_AVAILABLE:
            print("[!] mysql-connector not available in this environment")
            return False
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            if getattr(self.connection, 'is_connected', lambda: True)():
                return True
        except MySQLError as e:
            print(f"Error connecting to MySQL: {e}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        try:
            if self.connection:
                # mysql connector has is_connected()
                if getattr(self.connection, 'is_connected', lambda: True)():
                    self.connection.close()
        except Exception:
            pass
    
    def create_database(self):
        """Create securechat database if it doesn't exist"""
        if not MYSQL_AVAILABLE:
            print("[!] Skipping create_database(): mysql-connector not available")
            return False
        try:
            conn = mysql.connector.connect(host=self.host, user=self.user, password=self.password)
            cursor = conn.cursor()
            cursor.execute("CREATE DATABASE IF NOT EXISTS securechat")
            cursor.close()
            conn.close()
            return True
        except MySQLError as e:
            print(f"Error creating database: {e}")
            return False
    
    def create_users_table(self):
        """Create users table with email, username, salt, and password hash"""
        try:
            cursor = self.connection.cursor()
            create_table_query = """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                email VARCHAR(255) NOT NULL UNIQUE,
                username VARCHAR(255) NOT NULL UNIQUE,
                salt VARBINARY(16) NOT NULL,
                pwd_hash CHAR(64) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
            cursor.execute(create_table_query)
            self.connection.commit()
            cursor.close()
            return True
        except MySQLError as e:
            print(f"Error creating users table: {e}")
            return False
    
    def register_user(self, email, username, password):
        """
        Register new user with salted password hash
        Returns: (success: bool, message: str, salt: bytes or None)
        """
        try:
            cursor = self.connection.cursor()

            # Check if user already exists
            check_query = "SELECT email FROM users WHERE email = %s OR username = %s"
            cursor.execute(check_query, (email, username))
            if cursor.fetchone():
                cursor.close()
                return False, "User with this email or username already exists", None

            # Generate random salt (16 bytes)
            salt = os.urandom(16)

            # Compute salted hash: SHA256(salt || password)
            pwd_hash = hashlib.sha256(salt + password.encode()).hexdigest()

            # Insert user into database
            insert_query = "INSERT INTO users (email, username, salt, pwd_hash) VALUES (%s, %s, %s, %s)"
            cursor.execute(insert_query, (email, username, salt, pwd_hash))
            self.connection.commit()
            cursor.close()

            return True, "User registered successfully", salt

        except MySQLError as e:
            return False, f"Database error: {e}", None
    
    def authenticate_user(self, email, password):
        """
        Authenticate user by verifying salted password hash
        Returns: (success: bool, message: str, username: str or None)
        """
        try:
            cursor = self.connection.cursor()

            # Retrieve user data
            query = "SELECT username, salt, pwd_hash FROM users WHERE email = %s"
            cursor.execute(query, (email,))
            result = cursor.fetchone()
            cursor.close()

            if not result:
                return False, "User not found", None

            username, salt, stored_hash = result

            # Compute hash with provided password
            computed_hash = hashlib.sha256(salt + password.encode()).hexdigest()

            # Verify hash
            if computed_hash == stored_hash:
                return True, "Authentication successful", username
            else:
                return False, "Invalid password", None

        except MySQLError as e:
            return False, f"Database error: {e}", None
    
    def get_user_salt(self, email):
        """
        Retrieve salt for a user
        Returns: salt as bytes or None
        """
        try:
            cursor = self.connection.cursor()
            query = "SELECT salt FROM users WHERE email = %s"
            cursor.execute(query, (email,))
            result = cursor.fetchone()
            cursor.close()

            if result:
                return result[0]
            return None

        except MySQLError as e:
            print(f"Database error: {e}")
            return None


class SQLiteDatabaseManager:
    """Lightweight SQLite fallback compatible with DatabaseManager API."""

    def __init__(self, path='securechat.sqlite'):
        self.path = path
        self.connection = None

    def connect(self):
        self.connection = sqlite3.connect(self.path)
        # Return rows as tuples by default — keep API similar
        return True

    def disconnect(self):
        if self.connection:
            self.connection.close()

    def create_database(self):
        # SQLite doesn't need a separate create_database step
        return True

    def create_users_table(self):
        cur = self.connection.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            username TEXT NOT NULL UNIQUE,
            salt BLOB NOT NULL,
            pwd_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        self.connection.commit()
        return True

    def register_user(self, email, username, password):
        cur = self.connection.cursor()
        cur.execute("SELECT email FROM users WHERE email = ? OR username = ?", (email, username))
        if cur.fetchone():
            return False, "User with this email or username already exists", None
        salt = os.urandom(16)
        pwd_hash = hashlib.sha256(salt + password.encode()).hexdigest()
        cur.execute("INSERT INTO users (email, username, salt, pwd_hash) VALUES (?, ?, ?, ?)", (email, username, salt, pwd_hash))
        self.connection.commit()
        return True, "User registered successfully", salt

    def authenticate_user(self, email, password):
        cur = self.connection.cursor()
        cur.execute("SELECT username, salt, pwd_hash FROM users WHERE email = ?", (email,))
        row = cur.fetchone()
        if not row:
            return False, "User not found", None
        username, salt, stored_hash = row
        computed_hash = hashlib.sha256(salt + password.encode()).hexdigest()
        if computed_hash == stored_hash:
            return True, "Authentication successful", username
        return False, "Invalid password", None

    def get_user_salt(self, email):
        cur = self.connection.cursor()
        cur.execute("SELECT salt FROM users WHERE email = ?", (email,))
        row = cur.fetchone()
        if row:
            return row[0]
        return None

def initialize_database(host=None, user=None, password=None, database=None):
    """Initialize database using environment or provided credentials.

    Behavior:
    - Try to connect to MySQL using provided args or environment variables
      (DB_HOST, DB_USER, DB_PASS, DB_NAME).
    - If MySQL is unavailable or connection/auth fails, fall back to SQLite
      stored in `securechat.sqlite` so tests can run without a MySQL server.

    Returns a manager instance (MySQL DatabaseManager or SQLiteDatabaseManager)
    or None on unrecoverable error.
    """
    # Read from environment if not provided
    host = host or os.getenv('DB_HOST', 'localhost')
    user = user or os.getenv('DB_USER', 'scuser')
    password = password or os.getenv('DB_PASS', 'scpass')
    database = database or os.getenv('DB_NAME', 'securechat')

    mysql_mgr = DatabaseManager(host, user, password, database)
    # Attempt to create DB (may fail if no privileges) but proceed to connect
    try:
        mysql_mgr.create_database()
        if mysql_mgr.connect():
            mysql_mgr.create_users_table()
            return mysql_mgr
    except Exception:
        pass

    # Fall back to SQLite
    print("[*] Falling back to SQLite database (securechat.sqlite)")
    sqlite_mgr = SQLiteDatabaseManager(path='securechat.sqlite')
    if sqlite_mgr.connect():
        sqlite_mgr.create_users_table()
        return sqlite_mgr

    return None
