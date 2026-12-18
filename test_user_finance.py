
import sqlite3
import tempfile

from pathlib import Path

import auth
import auth_database
import user_finance as finance


original_paths = (
    auth.DB_PATH,
    auth_database.DB_PATH,
    finance.DB_PATH
)

try:

    with tempfile.TemporaryDirectory() as folder:

        test_db = Path(folder) / "finance_test.db"

        auth.DB_PATH = test_db
        auth_database.DB_PATH = test_db
        finance.DB_PATH = test_db

        # Create temporary tables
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
                    source TEXT,
                    bank_transaction_id TEXT
                )
            """)

        auth_database.upgrade_auth_database()

        password = "TestPassword123!"

        # Create two test users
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

        print("Test 1 passed: Two separate accounts")

        # Test 2: Default budgets
        assert finance.get_user_budget(user1) == 500000
        assert finance.get_user_budget(user2) == 500000

        print("Test 2 passed: Default budgets")

        # Test 3: Independent budgets
        assert finance.set_user_budget(user1, 700000)

        assert finance.get_user_budget(user1) == 700000
        assert finance.get_user_budget(user2) == 500000

        print("Test 3 passed: Independent budgets")

        # Test 4: Add expenses
        assert finance.add_user_expense(
            user1,
            "Food",
            10000,
            "Restaurant",
            "Lunch",
            "2026-12-01"
        )

        assert finance.add_user_expense(
            user2,
            "Shopping",
            25000,
            "Daiso",
            "Shopping",
            "2026-12-02"
        )

        print("Test 4 passed: Personal expenses")

        # Test 5: Expense isolation
        expenses1 = finance.get_user_expenses(
            user1, "2026-12"
        )

        expenses2 = finance.get_user_expenses(
            user2, "2026-12"
        )

        assert len(expenses1) == 1
        assert len(expenses2) == 1

        assert expenses1[0]["amount"] == 10000
        assert expenses2[0]["amount"] == 25000

        expense_id = expenses1[0]["id"]

        print("Test 5 passed: Expense isolation")

        # Test 6: Block unauthorized viewing
        assert finance.get_user_expense(
            user2, expense_id
        ) is None

        print("Test 6 passed: Unauthorized viewing blocked")

        # Test 7: Block unauthorized editing
        assert not finance.update_user_expense(
            user2,
            expense_id,
            "Food",
            99999,
            "Unauthorized",
            "Test",
            "2026-12-01"
        )

        print("Test 7 passed: Unauthorized editing blocked")

        # Test 8: Block unauthorized deletion
        assert not finance.delete_user_expense(
            user2, expense_id
        )

        print("Test 8 passed: Unauthorized deletion blocked")

        # Test 9: Authorized editing
        assert finance.update_user_expense(
            user1,
            expense_id,
            "Food",
            15000,
            "Restaurant",
            "Updated lunch",
            "2026-12-01"
        )

        assert finance.get_user_expense(
            user1, expense_id
        )["amount"] == 15000

        print("Test 9 passed: Authorized editing")

        # Test 10: Independent monthly analytics
        monthly1 = finance.get_user_monthly_data(user1)
        monthly2 = finance.get_user_monthly_data(user2)

        assert monthly1[0]["total"] == 15000
        assert monthly2[0]["total"] == 25000

        print("Test 10 passed: Independent analytics")

        # Test 11: Authorized deletion
        assert finance.delete_user_expense(
            user1, expense_id
        )

        assert len(finance.get_user_expenses(
            user1, "2026-12"
        )) == 0

        assert len(finance.get_user_expenses(
            user2, "2026-12"
        )) == 1

        print("Test 11 passed: Authorized deletion")

        # Test 12: Invalid amounts
        assert not finance.set_user_budget(
            user1, -1000
        )

        assert not finance.add_user_expense(
            user1,
            "Food",
            -500,
            "Restaurant",
            "Invalid",
            "2026-12-01"
        )

        print("Test 12 passed: Invalid amounts rejected")

        print("\nAll twelve user finance tests passed!")

finally:

    (
        auth.DB_PATH,
        auth_database.DB_PATH,
        finance.DB_PATH
    ) = original_paths
