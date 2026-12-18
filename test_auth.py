
import sqlite3
import tempfile

from pathlib import Path
from werkzeug.security import check_password_hash

import auth
import auth_database


original_auth_path = auth.DB_PATH
original_upgrade_path = auth_database.DB_PATH

try:

    with tempfile.TemporaryDirectory() as folder:

        test_db = Path(folder) / "test.db"

        auth.DB_PATH = test_db
        auth_database.DB_PATH = test_db

        # Create temporary database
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

        # Test 1: Successful registration
        success, message = auth.register_user(
            "Test User",
            "test@example.com",
            password,
            password
        )

        assert success
        print("Test 1 passed: Registration")

        # Test 2: Duplicate email
        success, message = auth.register_user(
            "Another User",
            "TEST@example.com",
            password,
            password
        )

        assert not success
        print("Test 2 passed: Duplicate email")

        # Test 3: Invalid email
        success, message = auth.register_user(
            "Test User",
            "invalid-email",
            password,
            password
        )

        assert not success
        print("Test 3 passed: Invalid email")

        # Test 4: Short password
        success, message = auth.register_user(
            "Test User",
            "second@example.com",
            "123",
            "123"
        )

        assert not success
        print("Test 4 passed: Short password")

        # Test 5: Password mismatch
        success, message = auth.register_user(
            "Test User",
            "second@example.com",
            password,
            "DifferentPassword123!"
        )

        assert not success
        print("Test 5 passed: Password mismatch")

        # Test 6: Invalid name
        success, message = auth.register_user(
            "",
            "second@example.com",
            password,
            password
        )

        assert not success
        print("Test 6 passed: Invalid name")

        # Check stored account
        conn = auth.get_auth_connection()

        try:

            user = conn.execute("""
                SELECT * FROM users
                WHERE email = ?
            """, ("test@example.com",)).fetchone()

            # Test 7: Password hashing
            assert user["password_hash"] != password

            assert check_password_hash(
                user["password_hash"],
                password
            )

            print("Test 7 passed: Password hashing")

            # Test 8: Personal budget
            budget = conn.execute("""
                SELECT amount FROM budget
                WHERE user_id = ?
            """, (user["id"],)).fetchone()

            assert budget["amount"] == 500000

            print("Test 8 passed: Personal budget")

            # Test 9: User lookup
            found_user = auth.get_user_by_id(
                user["id"]
            )

            assert found_user is not None
            assert found_user.name == "Test User"

            print("Test 9 passed: User lookup")

            # Test 10: No unwanted accounts
            count = conn.execute("""
                SELECT COUNT(*) FROM users
            """).fetchone()[0]

            assert count == 1

            print("Test 10 passed: Account count")

        finally:

            conn.close()

        print("\nAll ten registration tests passed!")

finally:

    auth.DB_PATH = original_auth_path
    auth_database.DB_PATH = original_upgrade_path
