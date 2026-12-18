
import sqlite3

from database import DB_PATH

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from email_validator import (
    validate_email,
    EmailNotValidError
)

from flask_login import UserMixin


# User model
class User(UserMixin):

    def __init__(self, id, name, email):

        self.id = id
        self.name = name
        self.email = email


# Database connection
def get_auth_connection():

    conn = sqlite3.connect(DB_PATH)

    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# Register a new user
def register_user(
    name,
    email,
    password,
    confirm_password
):

    name = name.strip()
    email = email.strip()

    # Validate name
    if len(name) < 2 or len(name) > 100:

        return False, "Enter a valid name."

    # Validate email
    try:

        valid_email = validate_email(
            email,
            check_deliverability=False
        )

        email = valid_email.normalized.lower()

    except EmailNotValidError:

        return False, "Enter a valid email address."

    # Validate password
    if len(password) < 12:

        return False, (
            "Password must contain at least "
            "12 characters."
        )

    if len(password) > 128:

        return False, "Password is too long."

    if password != confirm_password:

        return False, "Passwords do not match."

    conn = get_auth_connection()

    try:

        # Check duplicate email
        existing_user = conn.execute("""
            SELECT id FROM users
            WHERE email = ?
        """, (email,)).fetchone()

        if existing_user:

            return False, "Email is already registered."

        # Secure password hashing
        password_hash = generate_password_hash(
            password,
            method="pbkdf2:sha256:1000000"
        )

        # Create account
        cursor = conn.execute("""
            INSERT INTO users (
                name,
                email,
                password_hash
            )
            VALUES (?, ?, ?)
        """, (
            name,
            email,
            password_hash
        ))

        user_id = cursor.lastrowid

        # Create personal default budget
        conn.execute("""
            INSERT INTO budget (
                amount,
                user_id
            )
            VALUES (?, ?)
        """, (
            500000,
            user_id
        ))

        conn.commit()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:

        conn.rollback()

        return False, "Unable to create account."

    except sqlite3.Error:

        conn.rollback()

        return False, "Database error."

    finally:

        conn.close()


# Find user by ID
def get_user_by_id(user_id):

    conn = get_auth_connection()

    try:

        user = conn.execute("""
            SELECT id, name, email
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

        if user:

            return User(
                user["id"],
                user["name"],
                user["email"]
            )

        return None

    finally:

        conn.close()

# Authenticate a user
def authenticate_user(email, password):

    email = email.strip()

    if not email or not password:
        return None

    if len(password) > 128:
        return None

    try:

        valid_email = validate_email(
            email,
            check_deliverability=False
        )

        email = valid_email.normalized.lower()

    except EmailNotValidError:

        return None

    conn = get_auth_connection()

    try:

        user = conn.execute("""
            SELECT id, name, email, password_hash
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

        if user and check_password_hash(
            user["password_hash"],
            password
        ):

            return User(
                user["id"],
                user["name"],
                user["email"]
            )

        return None

    finally:

        conn.close()
