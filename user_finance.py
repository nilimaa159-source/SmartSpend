
import sqlite3

from contextlib import contextmanager
from datetime import date
from database import DB_PATH


CATEGORIES = {
    "Food",
    "Shopping",
    "Transport",
    "Rent",
    "Entertainment",
    "Education",
    "Other"
}


# Database connection
@contextmanager
def finance_connection():

    conn = sqlite3.connect(DB_PATH)

    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")

    try:

        yield conn

        conn.commit()

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# Get personal budget
def get_user_budget(user_id):

    with finance_connection() as conn:

        budget = conn.execute("""
            SELECT amount
            FROM budget
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        if budget is None:

            raise ValueError("User budget not found.")

        return budget["amount"]


# Update personal budget
def set_user_budget(user_id, amount):

    if type(amount) is not int or amount <= 0:
        return False

    if amount > 1000000000:
        return False

    with finance_connection() as conn:

        result = conn.execute("""
            UPDATE budget
            SET amount = ?
            WHERE user_id = ?
        """, (amount, user_id))

        return result.rowcount == 1


# Get personal monthly expenses
def get_user_expenses(user_id, selected_month):

    with finance_connection() as conn:

        return conn.execute("""
            SELECT *
            FROM expenses
            WHERE user_id = ?
            AND strftime('%Y-%m', date) = ?
            ORDER BY date DESC, id DESC
        """, (
            user_id,
            selected_month
        )).fetchall()


# Get monthly spending history
def get_user_monthly_data(user_id):

    with finance_connection() as conn:

        return conn.execute("""
            SELECT
                strftime('%Y-%m', date) AS month,
                SUM(amount) AS total
            FROM expenses
            WHERE user_id = ?
            GROUP BY strftime('%Y-%m', date)
            ORDER BY month
        """, (user_id,)).fetchall()


# Validate expense information
def validate_expense(
    category,
    amount,
    expense_date
):

    if category not in CATEGORIES:
        return False

    if type(amount) is not int:
        return False

    if amount <= 0 or amount > 1000000000:
        return False

    try:

        date.fromisoformat(expense_date)

    except (ValueError, TypeError):

        return False

    return True


# Add personal expense
def add_user_expense(
    user_id,
    category,
    amount,
    merchant,
    description,
    expense_date
):

    if not validate_expense(
        category,
        amount,
        expense_date
    ):

        return False

    with finance_connection() as conn:

        conn.execute("""
            INSERT INTO expenses (
                user_id,
                category,
                amount,
                merchant,
                description,
                date,
                source
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            category,
            amount,
            merchant,
            description,
            expense_date,
            "Manual"
        ))

        return True


# Find one personal expense
def get_user_expense(user_id, expense_id):

    with finance_connection() as conn:

        return conn.execute("""
            SELECT *
            FROM expenses
            WHERE id = ?
            AND user_id = ?
        """, (
            expense_id,
            user_id
        )).fetchone()


# Edit personal expense
def update_user_expense(
    user_id,
    expense_id,
    category,
    amount,
    merchant,
    description,
    expense_date
):

    if not validate_expense(
        category,
        amount,
        expense_date
    ):

        return False

    with finance_connection() as conn:

        result = conn.execute("""
            UPDATE expenses
            SET category = ?,
                amount = ?,
                merchant = ?,
                description = ?,
                date = ?
            WHERE id = ?
            AND user_id = ?
        """, (
            category,
            amount,
            merchant,
            description,
            expense_date,
            expense_id,
            user_id
        ))

        return result.rowcount == 1


# Delete personal expense
def delete_user_expense(user_id, expense_id):

    with finance_connection() as conn:

        result = conn.execute("""
            DELETE FROM expenses
            WHERE id = ?
            AND user_id = ?
        """, (
            expense_id,
            user_id
        ))

        return result.rowcount == 1
