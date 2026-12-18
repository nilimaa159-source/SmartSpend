
import sqlite3
from database import DB_PATH

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Check existing columns
cursor.execute("PRAGMA table_info(expenses)")

columns = [column[1] for column in cursor.fetchall()]

# Add merchant column
if "merchant" not in columns:

    cursor.execute("""
        ALTER TABLE expenses
        ADD COLUMN merchant TEXT DEFAULT ''
    """)

    print("Merchant column added.")

# Add description column
if "description" not in columns:

    cursor.execute("""
        ALTER TABLE expenses
        ADD COLUMN description TEXT DEFAULT ''
    """)

    print("Description column added.")

# Save changes
conn.commit()
conn.close()

print("Database upgraded successfully!")
