
import sqlite3

from database import DB_PATH


def upgrade_auth_database():

    conn = sqlite3.connect(DB_PATH)

    try:

        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("BEGIN")

        # Create users table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Check expenses table
        expense_columns = [
            column[1]
            for column in conn.execute(
                "PRAGMA table_info(expenses)"
            ).fetchall()
        ]

        # Add user ID to expenses
        if "user_id" not in expense_columns:

            conn.execute("""
                ALTER TABLE expenses
                ADD COLUMN user_id INTEGER
                REFERENCES users(id)
            """)

        # Check budget table
        budget_columns = [
            column[1]
            for column in conn.execute(
                "PRAGMA table_info(budget)"
            ).fetchall()
        ]

        # Add user ID to budget
        if "user_id" not in budget_columns:

            conn.execute("""
                ALTER TABLE budget
                ADD COLUMN user_id INTEGER
                REFERENCES users(id)
            """)

        # Create indexes
        conn.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_expenses_user_id
            ON expenses(user_id)
        """)

        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_budget_user_id
            ON budget(user_id)
        """)

        conn.commit()

        print("Users table created successfully!")
        print("Expenses table upgraded successfully!")
        print("Budget table upgraded successfully!")
        print("Database indexes created successfully!")
        print("Authentication database is ready!")

    except sqlite3.Error:

        conn.rollback()
        raise

    finally:

        conn.close()


if __name__ == "__main__":

    upgrade_auth_database()
