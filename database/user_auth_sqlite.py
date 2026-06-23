"""
SQLite-based user authentication (fallback when MySQL is not available)
"""

import sqlite3
import os
from argon2 import PasswordHasher
import re
from datetime import datetime

# SQLite database path
DB_PATH = os.path.join(os.path.dirname(__file__), "user_credentials.db")


def get_connection():
    """Get SQLite connection"""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as err:
        print(f"ERROR: {err}")
        return None


def create_tables():
    """Create users table if it doesn't exist"""
    conn = get_connection()
    if not conn:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ SQLite user database initialized")
        return True
    except sqlite3.Error as err:
        print(f"ERROR: {err}")
        return False


def hash_password(password):
    """Hash password using Argon2"""
    ph = PasswordHasher()
    return ph.hash(password)


def verify_password(password, password_hash):
    """Verify password against hash"""
    ph = PasswordHasher()
    try:
        ph.verify(password_hash, password)
        return True
    except:
        return False


def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_username(username):
    """Validate username format"""
    pattern = r'^[a-zA-Z0-9_]{3,20}$'
    return re.match(pattern, username) is not None


def username_exists(username):
    """Check if username already exists"""
    conn = get_connection()
    if not conn:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE username = ?", (username,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result is not None
    except sqlite3.Error as err:
        print(f"ERROR: {err}")
        return False


def email_exists(email):
    """Check if email already exists"""
    conn = get_connection()
    if not conn:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE email = ?", (email,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result is not None
    except sqlite3.Error as err:
        print(f"ERROR: {err}")
        return False


def register_user(full_name, email, username, password):
    """Register a new user with validation"""
    errors = []

    # Validation
    if not full_name or len(full_name.strip()) < 2:
        errors.append("Full name must be at least 2 characters.")

    if not validate_email(email):
        errors.append("Invalid email format.")

    if email_exists(email):
        errors.append("Email is already registered.")

    if not validate_username(username):
        errors.append("Username must be 3-20 characters (letters, numbers, underscore only).")

    if username_exists(username):
        errors.append("Username is already taken.")

    if len(password) < 6:
        errors.append("Password must be at least 6 characters.")

    if errors:
        return False, errors

    # Register user
    conn = get_connection()
    if not conn:
        return False, ["Could not connect to database."]

    try:
        cursor = conn.cursor()
        password_hash = hash_password(password)

        cursor.execute("""
            INSERT INTO users (full_name, email, username, password_hash)
            VALUES (?, ?, ?, ?)
        """, (full_name, email, username, password_hash))

        conn.commit()
        cursor.close()
        conn.close()

        return True, [f"✅ User registered successfully! Welcome {username}"]

    except sqlite3.Error as err:
        print(f"ERROR: {err}")
        return False, [f"Registration failed: {str(err)}"]


def login_user(username, password):
    """Login user with username and password"""
    errors = []

    if not username or not password:
        errors.append("Username and password are required.")
        return False, None, errors

    conn = get_connection()
    if not conn:
        return False, None, ["Could not connect to database."]

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, username, full_name, password_hash FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if not user:
            return False, None, ["Invalid username or password."]

        if not verify_password(password, user['password_hash']):
            return False, None, ["Invalid username or password."]

        return True, {
            'user_id': user['user_id'],
            'username': user['username'],
            'full_name': user['full_name']
        }, []

    except sqlite3.Error as err:
        print(f"ERROR: {err}")
        return False, None, [f"Login failed: {str(err)}"]


def get_user_by_id(user_id):
    """Get user details by user_id"""
    conn = get_connection()
    if not conn:
        return None

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, username, full_name, email FROM users WHERE user_id = ?", (user_id,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            return {
                'user_id': user['user_id'],
                'username': user['username'],
                'full_name': user['full_name'],
                'email': user['email']
            }
        return None
    except sqlite3.Error as err:
        print(f"ERROR: {err}")
        return None


def get_user_by_username(username):
    """Get user details by username"""
    conn = get_connection()
    if not conn:
        return None

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, username, full_name, email FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            return {
                'user_id': user['user_id'],
                'username': user['username'],
                'full_name': user['full_name'],
                'email': user['email']
            }
        return None
    except sqlite3.Error as err:
        print(f"ERROR: {err}")
        return None


# Initialize database on first import
create_tables()
