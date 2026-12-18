
import pandas as pd
import random
from pathlib import Path

# Reproducible random data
random.seed(42)

# Dataset location
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# Historical date range
dates = pd.date_range(
    start="2024-01-01",
    end="2025-12-31",
    freq="D"
)

# Spending categories
categories = {
    "Food": {
        "merchants": ["CU", "Restaurant", "Cafe"],
        "minimum": 3000,
        "maximum": 25000
    },
    "Shopping": {
        "merchants": ["Coupang", "Daiso", "Shopping Mall"],
        "minimum": 5000,
        "maximum": 80000
    },
    "Transport": {
        "merchants": ["Bus", "Subway", "Taxi"],
        "minimum": 1500,
        "maximum": 6000
    },
    "Entertainment": {
        "merchants": ["Cinema", "Netflix", "Game Center"],
        "minimum": 5000,
        "maximum": 30000
    },
    "Education": {
        "merchants": ["Bookstore", "Stationery Store"],
        "minimum": 5000,
        "maximum": 50000
    },
    "Other": {
        "merchants": ["Pharmacy", "Convenience Store"],
        "minimum": 2000,
        "maximum": 20000
    }
}

transactions = []

# Generate different spending patterns
# for each historical month
monthly_factors = {
    str(month): random.uniform(0.75, 1.25)
    for month in dates.to_period("M").unique()
}

for day in dates:

    month = str(day.to_period("M"))
    factor = monthly_factors[month]

    # Monthly rent
    if day.day == 1:

        transactions.append({
            "date": day.strftime("%Y-%m-%d"),
            "category": "Rent",
            "merchant": "Apartment",
            "amount": random.randint(2500, 3500) * 100,
            "description": "Simulated monthly rent"
        })

    # Number of daily transactions
    number_of_transactions = random.randint(0, 4)

    # More spending opportunities on weekends
    if day.weekday() >= 5:
        number_of_transactions += 1

    for i in range(number_of_transactions):

        category = random.choices(
            list(categories.keys()),
            weights=[40, 15, 25, 8, 5, 7],
            k=1
        )[0]

        details = categories[category]

        merchant = random.choice(
            details["merchants"]
        )

        amount = random.randint(
            details["minimum"],
            details["maximum"]
        )

        amount = round(amount * factor / 100) * 100

        transactions.append({
            "date": day.strftime("%Y-%m-%d"),
            "category": category,
            "merchant": merchant,
            "amount": amount,
            "description": "Simulated transaction"
        })

# Convert transactions into a DataFrame
df = pd.DataFrame(transactions)

# Sort transactions by date
df = df.sort_values("date").reset_index(drop=True)

# Add transaction IDs
df.insert(0, "id", range(1, len(df) + 1))

# Save dataset
file_path = DATA_DIR / "historical_expenses.csv"

df.to_csv(file_path, index=False)

# Display dataset information
print("\nDataset generated successfully!")
print("File:", file_path)
print("Total transactions:", len(df))
print("Start date:", df["date"].min())
print("End date:", df["date"].max())
print("Total spending:", format(df["amount"].sum(), ","))
print("\nFirst five transactions:")
print(df.head())

print("\nTransactions by category:")
print(df["category"].value_counts())
