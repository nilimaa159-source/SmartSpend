
import csv
import sqlite3

from datetime import date
from database import DB_PATH
from categorization import categorize_transaction


# Upgrade bank database for multiple users
def upgrade_bank_database():

    conn = sqlite3.connect(DB_PATH)

    try:

        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("BEGIN")

        columns = [
            column[1]
            for column in conn.execute(
                "PRAGMA table_info(expenses)"
            ).fetchall()
        ]

        if "user_id" not in columns:

            raise ValueError(
                "Run auth_database.py first."
            )

        if "bank_transaction_id" not in columns:

            conn.execute("""
                ALTER TABLE expenses
                ADD COLUMN bank_transaction_id TEXT
            """)

        if "source" not in columns:

            conn.execute("""
                ALTER TABLE expenses
                ADD COLUMN source TEXT DEFAULT 'Manual'
            """)

        # Remove the old global duplicate index
        conn.execute("""
            DROP INDEX IF EXISTS unique_bank_transaction
        """)

        # Create user-specific duplicate detection
        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_user_bank_transaction
            ON expenses(user_id, bank_transaction_id)
        """)

        conn.commit()

        print("Multi-user bank database is ready!")

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# Import transactions for a specific user
def import_bank_transactions(file, user_id):

    results = {
        "imported": 0,
        "duplicates": 0,
        "invalid": 0,
        "total": 0
    }

    reader = csv.DictReader(file)

    required_columns = {
        "transaction_id",
        "date",
        "merchant",
        "amount",
        "description"
    }

    if not required_columns.issubset(
        reader.fieldnames or []
    ):

        raise ValueError("Invalid CSV file format.")

    conn = sqlite3.connect(DB_PATH)

    try:

        conn.execute("PRAGMA foreign_keys = ON")

        # Verify that the user exists
        user = conn.execute("""
            SELECT id FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

        if user is None:

            raise ValueError("Invalid user account.")

        for row in reader:

            results["total"] += 1

            try:

                transaction_id = (
                    row["transaction_id"].strip()
                )

                merchant = row["merchant"].strip()

                description = (
                    row["description"] or ""
                ).strip()

                amount = int(row["amount"])

                transaction_date = date.fromisoformat(
                    row["date"]
                ).isoformat()

                # Validate transaction
                if (
                    not transaction_id
                    or not merchant
                    or len(transaction_id) > 200
                    or len(merchant) > 200
                    or len(description) > 1000
                    or amount <= 0
                    or amount > 1000000000
                    or transaction_date >
                    date.today().isoformat()
                ):

                    results["invalid"] += 1
                    continue

                category = categorize_transaction(
                    merchant
                )

                # Insert only for the selected user
                result = conn.execute("""
                    INSERT INTO expenses (
                        user_id,
                        category,
                        amount,
                        merchant,
                        description,
                        date,
                        bank_transaction_id,
                        source
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(
                        user_id,
                        bank_transaction_id
                    )
                    DO NOTHING
                """, (
                    user_id,
                    category,
                    amount,
                    merchant,
                    description,
                    transaction_date,
                    transaction_id,
                    "Bank Import"
                ))

                if result.rowcount == 1:

                    results["imported"] += 1

                else:

                    results["duplicates"] += 1

            except (
                ValueError,
                TypeError,
                KeyError,
                AttributeError
            ):

                results["invalid"] += 1

        conn.commit()

        return results

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


if __name__ == "__main__":

    upgrade_bank_database()
