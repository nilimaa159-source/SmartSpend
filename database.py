
import sqlite3

from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "smartspend.db"


def create_database():

    conn = sqlite3.connect(DB_PATH)

    try:

        conn.execute("PRAGMA foreign_keys = ON")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS budget (
                id INTEGER PRIMARY KEY,
                amount INTEGER NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                amount INTEGER NOT NULL,
                date TEXT DEFAULT CURRENT_DATE
            )
        """)

        columns = [
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(expenses)"
            )
        ]

        if "merchant" not in columns:

            conn.execute("""
                ALTER TABLE expenses
                ADD COLUMN merchant TEXT DEFAULT ''
            """)

        if "description" not in columns:

            conn.execute("""
                ALTER TABLE expenses
                ADD COLUMN description TEXT DEFAULT ''
            """)

        conn.commit()

    finally:

        conn.close()

    print("Database is ready!")


if __name__ == "__main__":

    create_database()
