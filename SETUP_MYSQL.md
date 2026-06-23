# User Authentication Setup Guide

## Overview
The system now includes user registration and login with MySQL database for persistent user management.

## Features
- **User Registration**: New users can register with email validation and unique username/email checks
- **User Login**: Secure password verification using bcrypt hashing
- **Password Security**: Passwords are hashed using bcrypt (not stored in plain text)
- **Validation**: 
  - Username: 3-20 characters (letters, numbers, underscore)
  - Email: Valid email format, must be unique
  - Password: Minimum 6 characters

## Setup Instructions

### 1. Install Required Dependencies
```bash
pip install -r requirements.txt
```

This will install:
- `mysql-connector-python` - MySQL database driver
- `bcrypt` - Password hashing library

### 2. Configure MySQL

#### Option A: Using Default Configuration (Recommended for Development)
The system uses default configuration:
```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",      # Empty password (default MySQL)
    "database": "student_placement"
}
```

#### Option B: Using Custom MySQL Configuration
Edit `database/user_manager.py` and update the `DB_CONFIG` dictionary:
```python
DB_CONFIG = {
    "host": "your_host",
    "user": "your_username",
    "password": "your_password",
    "database": "student_placement"
}
```

### 3. Install and Start MySQL

**Windows (using MySQL installer):**
1. Download from https://dev.mysql.com/downloads/mysql/
2. Install MySQL Server
3. Start MySQL Service (it usually auto-starts)

**Windows (using Docker):**
```bash
docker run --name mysql-placement -e MYSQL_ALLOW_EMPTY_PASSWORD=yes -p 3306:3306 -d mysql:latest
```

**macOS/Linux:**
```bash
# Using Homebrew (macOS)
brew install mysql-server
brew services start mysql-server

# Using apt (Linux)
sudo apt-get install mysql-server
sudo systemctl start mysql
```

### 4. Verify MySQL is Running
```bash
mysql -u root
```

If you see the MySQL prompt `mysql>`, MySQL is running correctly.

### 5. Run the Application
```bash
cd app
streamlit run app.py
```

The system will automatically:
1. Create the `student_placement` database
2. Create the `users` table with all required fields
3. Display registration and login pages

## User Database Schema

### users table
```sql
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
)
```

## Registration Form Fields
- **Full Name**: Display name (2+ characters)
- **Email**: Valid email (must be unique)
- **Username**: 3-20 characters, alphanumeric + underscore (must be unique)
- **Password**: 6+ characters
- **Confirm Password**: Must match password

## Login Process
1. Enter username
2. Enter password
3. System verifies credentials against the database
4. On success: User is logged in and can access the placement prediction system
5. On failure: Error message displays (e.g., "Invalid username or password")

## Important Notes
- Passwords are never stored in plain text - only secure bcrypt hashes
- The database auto-creates on first run
- Users are session-specific - login is required each time the app restartsAfter successful login:
- Prediction page opens
- User information is stored in Streamlit session state
- User can log out from the sidebar

## Troubleshooting

### "Cannot connect to MySQL"
- Ensure MySQL service is running
- Check host, user, and password in `DB_CONFIG`
- Try connecting manually: `mysql -u root`

### "Database does not exist"
- The app auto-creates it on first run
- If error persists, manually create:
```sql
CREATE DATABASE student_placement;
```

### "username or email already exists"
- The username/email is already registered
- Try a different username/email
- Or use the login page if already registered

### Password hashing fails
- Ensure `bcrypt` is installed: `pip install bcrypt`

## Sample Test User
After running the app once, you can register test users:
- Full Name: John Doe
- Email: john@example.com
- Username: john_doe
- Password: test123

Then use these credentials to login.
