
import sqlite3
import tempfile

from pathlib import Path

import auth
import auth_database


original_auth_path = auth.DB_PATH
original_upgrade_path = auth_database.DB_PATH

try:

    with tempfile.TemporaryDirectory() as folder:

        test_db = Path(folder) / "test_login.db"

        auth.DB_PATH = test_db
        auth_database.DB_PATH = test_db

        with sqlite3.connect(test_db) as conn:

            conn.execute("""
                CREATE TABLE budget (
                    id INTEGER PRIMARY KEY,
                    amount INTEGER NOT NULL
                )
            """)

            conn.execute("""
                CREATE TABLE expenses (
                    id INTEGER PRIMARY KEY,
                    category TEXT NOT NULL,
                    amount INTEGER NOT NULL
                )
            """)

        auth_database.upgrade_auth_database()

        password = "TestPassword123!"

        success, message = auth.register_user(
            "Test User",
            "test@example.com",
            password,
            password
        )

        assert success
        print("Test 1 passed: Account creation")

        # Correct login
        user = auth.authenticate_user(
            "test@example.com",
            password
        )

        assert user is not None
        print("Test 2 passed: Correct login")

        # Incorrect password
        assert auth.authenticate_user(
            "test@example.com",
            "WrongPassword"
        ) is None

        print("Test 3 passed: Wrong password")

        # Unknown email
        assert auth.authenticate_user(
            "unknown@example.com",
            password
        ) is None

        print("Test 4 passed: Unknown email")

        # Empty email
        assert auth.authenticate_user(
            "",
            password
        ) is None

        print("Test 5 passed: Empty email")

        # Empty password
        assert auth.authenticate_user(
            "test@example.com",
            ""
        ) is None

        print("Test 6 passed: Empty password")

        # Case insensitive email
        assert auth.authenticate_user(
            "TEST@example.com",
            password
        ) is not None

        print("Test 7 passed: Email normalization")

        # Email whitespace
        assert auth.authenticate_user(
            "  test@example.com  ",
            password
        ) is not None

        print("Test 8 passed: Email whitespace")

        # User information
        assert user.name == "Test User"
        assert user.email == "test@example.com"

        print("Test 9 passed: User information")

        # Flask-Login user model
        assert user.is_authenticated
        assert user.is_active
        assert not user.is_anonymous
        assert user.get_id() == str(user.id)

        print("Test 10 passed: User model")

        print("\nAll ten login tests passed!")

finally:

    auth.DB_PATH = original_auth_path
    auth_database.DB_PATH = original_upgrade_path
