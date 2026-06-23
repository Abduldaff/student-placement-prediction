import mysql.connector
from argon2 import PasswordHasher
import re
from datetime import datetime

# MySQL Configuration
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",  # Update with your MySQL password
    "database": "student_placement"
}


def get_connection():
    """Establish MySQL connection"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        if err.errno == 2003:
            print("ERROR: Cannot connect to MySQL. Make sure MySQL is running.")
            return None
        elif err.errno == 1049:
            print("ERROR: Database 'student_placement' does not exist. Creating database...")
            create_database()
            try:
                conn = mysql.connector.connect(**DB_CONFIG)
                return conn
            except mysql.connector.Error as err2:
                print(f"ERROR: Failed to connect after creating database: {err2}")
                return None
        else:
            print(f"ERROR: {err}")
            return None


def test_connection():
    """Test if MySQL connection is available"""
    conn = get_connection()
    if conn:
        conn.close()
        return True
    return False


def create_database():
    """Create database and users table if they don't exist"""
    try:
        # Connect without specifying database
        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"]
        )
        cursor = conn.cursor()

        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        conn.commit()

        # Connect to the database
        conn.close()
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                username VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Database and users table created successfully")

    except mysql.connector.Error as err:
        print(f"ERROR: {err}")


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
    """Validate username format (alphanumeric and underscore only)"""
    pattern = r'^[a-zA-Z0-9_]{3,20}$'
    return re.match(pattern, username) is not None


def username_exists(username):
    """Check if username already exists"""
    conn = get_connection()
    if not conn:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE username = %s", (username,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result is not None
    except mysql.connector.Error as err:
        print(f"ERROR: {err}")
        return False


def email_exists(email):
    """Check if email already exists"""
    conn = get_connection()
    if not conn:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE email = %s", (email,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result is not None
    except mysql.connector.Error as err:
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
            VALUES (%s, %s, %s, %s)
        """, (full_name, email, username, password_hash))

        conn.commit()
        cursor.close()
        conn.close()

        return True, [f"✅ User registered successfully! Welcome {username}"]

    except mysql.connector.Error as err:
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
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT user_id, username, full_name, password_hash FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if not user:
            return False, None, ["Invalid username or password."]

        if not verify_password(password, user['password_hash']):
            return False, None, ["Invalid username or password."]

        return True, user, []

    except mysql.connector.Error as err:
        print(f"ERROR: {err}")
        return False, None, [f"Login failed: {str(err)}"]


def get_user_by_id(user_id):
    """Get user details by user_id"""
    conn = get_connection()
    if not conn:
        return None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT user_id, username, full_name, email FROM users WHERE user_id = %s", (user_id,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    except mysql.connector.Error as err:
        print(f"ERROR: {err}")
        return None


def get_user_by_username(username):
    """Get user details by username"""
    conn = get_connection()
    if not conn:
        return None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT user_id, username, full_name, email FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    except mysql.connector.Error as err:
        print(f"ERROR: {err}")
        return None


# Initialize database on first import
create_database()
