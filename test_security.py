
import os
import io
import re
import secrets
import sqlite3
import tempfile

from pathlib import Path
from datetime import date

import database
import auth
import auth_database
import user_finance
import bank_import


modules = [
    database,
    auth,
    auth_database,
    user_finance,
    bank_import
]

original_paths = [
    module.DB_PATH for module in modules
]

original_secret = os.environ.get(
    "SMARTSPEND_SECRET_KEY"
)


def get_csrf(client, path):

    response = client.get(path)

    assert response.status_code == 200

    match = re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        response.get_data(as_text=True)
    )

    assert match is not None

    return match.group(1)


try:

    with tempfile.TemporaryDirectory() as folder:

        test_db = Path(folder) / "security_test.db"

        for module in modules:

            module.DB_PATH = test_db

        os.environ["SMARTSPEND_SECRET_KEY"] = (
            secrets.token_hex(32)
        )

        from app import app

        app.config["TESTING"] = True

        client1 = app.test_client()
        client2 = app.test_client()
        guest = app.test_client()

        password = "TestPassword123!"

        # Create two independent accounts
        assert auth.register_user(
            "Security User One",
            "security1@example.com",
            password,
            password
        )[0]

        assert auth.register_user(
            "Security User Two",
            "security2@example.com",
            password,
            password
        )[0]

        user1 = auth.authenticate_user(
            "security1@example.com",
            password
        ).id

        user2 = auth.authenticate_user(
            "security2@example.com",
            password
        ).id

        print("Test 1 passed: Independent accounts")

        # Guest dashboard access
        response = guest.get("/")

        assert response.status_code == 302
        assert "/login" in response.location

        print("Test 2 passed: Guest dashboard blocked")

        # Guest account access
        response = guest.get("/account")

        assert response.status_code == 302

        print("Test 3 passed: Guest account blocked")

        # Login without CSRF
        response = guest.post("/login", data={
            "email": "security1@example.com",
            "password": password
        })

        assert response.status_code == 400

        print("Test 4 passed: Missing CSRF rejected")

        # Incorrect password
        token = get_csrf(guest, "/login")

        response = guest.post("/login", data={
            "email": "security1@example.com",
            "password": "WrongPassword",
            "csrf_token": token
        })

        assert b"Invalid email or password" in response.data

        assert guest.get("/").status_code == 302

        print("Test 5 passed: Invalid login rejected")

        # Login both users
        for client, email in [
            (client1, "security1@example.com"),
            (client2, "security2@example.com")
        ]:

            token = get_csrf(client, "/login")

            response = client.post("/login", data={
                "email": email,
                "password": password,
                "csrf_token": token
            })

            assert response.status_code == 302
            assert client.get("/").status_code == 200

        print("Test 6 passed: Valid login sessions")

        # Independent budgets
        token1 = get_csrf(client1, "/")

        response = client1.post("/set_budget", data={
            "amount": 750000,
            "csrf_token": token1
        })

        assert response.status_code == 302

        assert user_finance.get_user_budget(user1) == 750000
        assert user_finance.get_user_budget(user2) == 500000

        print("Test 7 passed: Independent budgets")

        # Add a personal expense
        today = date.today().isoformat()

        response = client1.post("/add_expense", data={
            "category": "Food",
            "amount": 15000,
            "merchant": "PrivateTestMerchant",
            "description": "Security test",
            "date": today,
            "csrf_token": token1
        })

        assert response.status_code == 302

        expenses = user_finance.get_user_expenses(
            user1, today[:7]
        )

        assert len(expenses) == 1

        expense_id = expenses[0]["id"]

        print("Test 8 passed: Personal expense creation")

        # Check dashboard isolation
        assert b"PrivateTestMerchant" in client1.get("/").data

        assert b"PrivateTestMerchant" not in client2.get("/").data

        print("Test 9 passed: Dashboard isolation")

        # Unauthorized viewing
        response = client2.get(
            f"/edit_expense/{expense_id}"
        )

        assert response.status_code == 404

        print("Test 10 passed: Unauthorized viewing blocked")

        # Unauthorized editing
        token2 = get_csrf(client2, "/")

        response = client2.post(
            f"/edit_expense/{expense_id}",
            data={
                "category": "Food",
                "amount": 999999,
                "date": today,
                "csrf_token": token2
            }
        )

        assert response.status_code == 404

        print("Test 11 passed: Unauthorized editing blocked")

        # Unauthorized deletion
        response = client2.post(
            f"/delete_expense/{expense_id}",
            data={"csrf_token": token2}
        )

        assert response.status_code == 404

        assert user_finance.get_user_expense(
            user1, expense_id
        ) is not None

        print("Test 12 passed: Unauthorized deletion blocked")

        # CSRF protection on budget updates
        response = client1.post(
            "/set_budget",
            data={"amount": 100}
        )

        assert response.status_code == 400

        assert user_finance.get_user_budget(user1) == 750000

        print("Test 13 passed: Financial CSRF protection")

        # Independent bank imports
        sample = (
            "transaction_id,date,merchant,amount,description\n"
            f"SEC001,{today},Starbucks,5000,Coffee\n"
        )

        for client, token in [
            (client1, token1),
            (client2, token2)
        ]:

            response = client.post(
                "/import_bank",
                data={
                    "csrf_token": token,
                    "bank_file": (
                        io.BytesIO(sample.encode()),
                        "sample.csv"
                    )
                },
                content_type="multipart/form-data"
            )

            assert response.status_code == 302
            assert "imported=1" in response.location

        assert len(user_finance.get_user_expenses(
            user1, today[:7]
        )) == 2

        assert len(user_finance.get_user_expenses(
            user2, today[:7]
        )) == 1

        print("Test 14 passed: Independent bank imports")

        # Security headers
        response = client1.get("/")

        assert response.headers["X-Frame-Options"] == "DENY"

        assert response.headers[
            "X-Content-Type-Options"
        ] == "nosniff"

        assert "no-store" in response.headers["Cache-Control"]

        print("Test 15 passed: Security headers")

        # Logout
        response = client1.post(
            "/logout",
            data={"csrf_token": token1}
        )

        assert response.status_code == 302
        assert client1.get("/").status_code == 302

        # Other user's session remains active
        assert client2.get("/").status_code == 200

        print("Test 16 passed: Secure independent logout")

        print("\nAll sixteen security tests passed!")

finally:

    for module, original_path in zip(
        modules, original_paths
    ):

        module.DB_PATH = original_path

    if original_secret is None:

        os.environ.pop(
            "SMARTSPEND_SECRET_KEY", None
        )

    else:

        os.environ["SMARTSPEND_SECRET_KEY"] = (
            original_secret
        )
