
import sqlite3
import tempfile
import io

from pathlib import Path
from datetime import date

import auth
import auth_database
import bank_import
import user_finance as finance


original_paths = (
    auth.DB_PATH,
    auth_database.DB_PATH,
    bank_import.DB_PATH,
    finance.DB_PATH
)

try:

    with tempfile.TemporaryDirectory() as folder:

        test_db = Path(folder) / "bank_test.db"

        auth.DB_PATH = test_db
        auth_database.DB_PATH = test_db
        bank_import.DB_PATH = test_db
        finance.DB_PATH = test_db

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
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    amount INTEGER NOT NULL,
                    merchant TEXT,
                    description TEXT,
                    date TEXT,
                    bank_transaction_id TEXT,
                    source TEXT DEFAULT 'Manual'
                )
            """)

            conn.execute("""
                CREATE UNIQUE INDEX unique_bank_transaction
                ON expenses(bank_transaction_id)
            """)

        auth_database.upgrade_auth_database()
        bank_import.upgrade_bank_database()

        print("Test 1 passed: Database upgrade")

        password = "TestPassword123!"

        # Create two test accounts
        assert auth.register_user(
            "User One",
            "userone@example.com",
            password,
            password
        )[0]

        assert auth.register_user(
            "User Two",
            "usertwo@example.com",
            password,
            password
        )[0]

        user1 = auth.authenticate_user(
            "userone@example.com",
            password
        ).id

        user2 = auth.authenticate_user(
            "usertwo@example.com",
            password
        ).id

        print("Test 2 passed: Two user accounts")

        today = date.today().isoformat()
        month = today[:7]

        sample_csv = (
            "transaction_id,date,merchant,amount,description\n"
            f"BANK001,{today},Starbucks,6500,Coffee\n"
            f"BANK002,{today},Daiso,12000,Shopping\n"
            f"BANK003,{today},Subway,1500,Transport\n"
        )

        # Test 3: User 1 imports transactions
        result = bank_import.import_bank_transactions(
            io.StringIO(sample_csv),
            user1
        )

        assert result["imported"] == 3
        assert result["duplicates"] == 0

        print("Test 3 passed: User 1 import")

        # Test 4: Duplicate detection
        result = bank_import.import_bank_transactions(
            io.StringIO(sample_csv),
            user1
        )

        assert result["imported"] == 0
        assert result["duplicates"] == 3

        print("Test 4 passed: Duplicate detection")

        # Test 5: User 2 imports same file
        result = bank_import.import_bank_transactions(
            io.StringIO(sample_csv),
            user2
        )

        assert result["imported"] == 3
        assert result["duplicates"] == 0

        print("Test 5 passed: Independent bank import")

        # Test 6: User transaction isolation
        expenses1 = finance.get_user_expenses(
            user1, month
        )

        expenses2 = finance.get_user_expenses(
            user2, month
        )

        assert len(expenses1) == 3
        assert len(expenses2) == 3

        assert all(
            e["user_id"] == user1
            for e in expenses1
        )

        assert all(
            e["user_id"] == user2
            for e in expenses2
        )

        print("Test 6 passed: Transaction isolation")

        # Test 7: Automatic categorization
        categories = {
            e["merchant"]: e["category"]
            for e in expenses1
        }

        assert categories["Starbucks"] == "Food"
        assert categories["Daiso"] == "Shopping"
        assert categories["Subway"] == "Transport"

        print("Test 7 passed: Automatic categorization")

        # Test 8: Transaction source
        assert all(
            e["source"] == "Bank Import"
            for e in expenses1
        )

        print("Test 8 passed: Transaction source")

        # Test 9: Invalid amount
        invalid_csv = (
            "transaction_id,date,merchant,amount,description\n"
            f"INVALID001,{today},Bus,-500,Invalid\n"
        )

        result = bank_import.import_bank_transactions(
            io.StringIO(invalid_csv),
            user1
        )

        assert result["invalid"] == 1
        assert result["imported"] == 0

        print("Test 9 passed: Invalid amount rejected")

        # Test 10: Invalid user
        try:

            bank_import.import_bank_transactions(
                io.StringIO(sample_csv),
                999999
            )

        except ValueError:

            print("Test 10 passed: Invalid user rejected")

        else:

            raise AssertionError(
                "Invalid user was accepted."
            )

        # Test 11: Independent spending totals
        assert sum(
            e["amount"] for e in expenses1
        ) == 20000

        assert sum(
            e["amount"] for e in expenses2
        ) == 20000

        print("Test 11 passed: Independent spending")

        # Test 12: Unauthorized deletion
        assert not finance.delete_user_expense(
            user2,
            expenses1[0]["id"]
        )

        assert len(finance.get_user_expenses(
            user1, month
        )) == 3

        print("Test 12 passed: Unauthorized deletion blocked")

        print("\nAll twelve multi-user bank tests passed!")

finally:

    (
        auth.DB_PATH,
        auth_database.DB_PATH,
        bank_import.DB_PATH,
        finance.DB_PATH
    ) = original_paths
