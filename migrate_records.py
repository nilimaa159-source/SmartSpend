
import sqlite3

from database import DB_PATH
from getpass import getpass
from auth import authenticate_user


def migrate_records():

    print("SmartSpend Financial Record Migration")

    email = input("Enter your registered email: ").strip()

    password = getpass("Enter your password: ")

    user = authenticate_user(email, password)

    if user is None:
        print("Authentication failed.")
        return

    conn = sqlite3.connect(DB_PATH)

    try:

        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("BEGIN IMMEDIATE")

        legacy_expenses = conn.execute("""
            SELECT COUNT(*)
            FROM expenses
            WHERE user_id IS NULL
        """).fetchone()[0]

        legacy_budgets = conn.execute("""
            SELECT id, amount
            FROM budget
            WHERE user_id IS NULL
        """).fetchall()

        print("\nTarget account:", user.email)
        print("Unassigned expenses:", legacy_expenses)
        print("Unassigned budgets:", len(legacy_budgets))

        if legacy_expenses == 0 and not legacy_budgets:

            print("No records need migration.")
            return

        if len(legacy_budgets) > 1:

            print("Multiple old budgets found.")
            print("Migration cancelled for safety.")
            return

        if legacy_budgets:

            print("Previous budget:", legacy_budgets[0][1])
            print("This will replace your current budget.")

        print("\nContinue only if all old records belong to you.")

        confirmation = input(
            "Type MIGRATE to confirm: "
        )

        if confirmation != "MIGRATE":

            print("Migration cancelled.")
            return

        result = conn.execute("""
            UPDATE expenses
            SET user_id = ?
            WHERE user_id IS NULL
        """, (user.id,))

        migrated_count = result.rowcount

        if legacy_budgets:

            old_id, old_amount = legacy_budgets[0]

            result = conn.execute("""
                UPDATE budget
                SET amount = ?
                WHERE user_id = ?
            """, (old_amount, user.id))

            if result.rowcount != 1:

                raise ValueError(
                    "Personal budget not found."
                )

            conn.execute("""
                DELETE FROM budget
                WHERE id = ?
                AND user_id IS NULL
            """, (old_id,))

        conn.commit()

        print("\nMigration completed successfully!")
        print("Expenses migrated:", migrated_count)

    except (sqlite3.Error, ValueError) as error:

        conn.rollback()

        print("Migration failed:", error)
        print("No changes were committed.")

    finally:

        conn.close()


if __name__ == "__main__":

    migrate_records()
