
import pandas as pd
from pathlib import Path

# File locations
BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "historical_expenses.csv"
OUTPUT_FILE = BASE_DIR / "data" / "ml_dataset.csv"

# Load historical transactions
df = pd.read_csv(INPUT_FILE)

# Data preprocessing
df["date"] = pd.to_datetime(
    df["date"], errors="coerce"
)

df["amount"] = pd.to_numeric(
    df["amount"], errors="coerce"
)

df = df.dropna(
    subset=["date", "amount", "category"]
)

df = df[df["amount"] > 0]

df = df.drop_duplicates(subset=["id"])

df = df.sort_values("date")

# Extract year and month
df["year_month"] = df["date"].dt.to_period("M")

categories = [
    "Food",
    "Shopping",
    "Transport",
    "Rent",
    "Entertainment",
    "Education",
    "Other"
]

ml_records = []

# Process each historical month
for month, monthly_data in df.groupby("year_month"):

    final_monthly_spending = int(
        monthly_data["amount"].sum()
    )

    days_in_month = month.days_in_month

    # Generate one observation for each day
    for day in range(1, days_in_month + 1):

        # Only use transactions available
        # up to the selected day
        current_data = monthly_data[
            monthly_data["date"].dt.day <= day
        ]

        total_spent = int(
            current_data["amount"].sum()
        )

        average_daily = total_spent / day

        record = {
            "year_month": str(month),
            "month": month.month,
            "day_of_month": day,
            "days_in_month": days_in_month,
            "remaining_days": days_in_month - day,
            "total_spent": total_spent,
            "average_daily": round(average_daily, 2),
            "transaction_count": len(current_data)
        }

        # Extract spending by category
        for category in categories:

            category_total = current_data.loc[
                current_data["category"] == category,
                "amount"
            ].sum()

            column_name = (
                category.lower() + "_spending"
            )

            record[column_name] = int(category_total)

        # Machine learning target
        record["final_monthly_spending"] = (
            final_monthly_spending
        )

        ml_records.append(record)

# Create the processed dataset
ml_df = pd.DataFrame(ml_records)

# Sort observations chronologically
ml_df = ml_df.sort_values(
    ["year_month", "day_of_month"]
).reset_index(drop=True)

# Save processed dataset
ml_df.to_csv(OUTPUT_FILE, index=False)

# Display results
print("\nData preprocessing completed!")
print("Original transactions:", len(df))
print("ML observations:", len(ml_df))
print("Total columns:", len(ml_df.columns))
print("Missing values:", ml_df.isnull().sum().sum())

print("\nDataset columns:")
print(ml_df.columns.tolist())

print("\nFirst five observations:")
print(ml_df.head())

print("\nSaved file:")
print(OUTPUT_FILE)
