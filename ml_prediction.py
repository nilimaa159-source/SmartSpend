
import pandas as pd
import joblib
import calendar
import json
import math

from datetime import date
from pathlib import Path

# File locations
BASE_DIR = Path(__file__).resolve().parent

MODEL_FILE = (
    BASE_DIR / "models" / "spending_model.joblib"
)

METRICS_FILE = (
    BASE_DIR / "models" / "model_metrics.json"
)

# Spending categories
CATEGORIES = [
    "Food",
    "Shopping",
    "Transport",
    "Rent",
    "Entertainment",
    "Education",
    "Other"
]


def predict_ml_spending(
    budget,
    expenses,
    selected_month
):

    today = date.today()

    # Only predict the current month
    if selected_month != today.strftime("%Y-%m"):
        return None

    # Check whether the model exists
    if not MODEL_FILE.exists():
        return None

    # Load the locally trained model
    model_data = joblib.load(MODEL_FILE)

    model = model_data["model"]
    features = model_data["features"]

    # Calendar information
    days_in_month = calendar.monthrange(
        today.year,
        today.month
    )[1]

    day_of_month = today.day

    remaining_days = (
        days_in_month - day_of_month
    )

    # Exclude future-dated transactions
    current_expenses = [
        expense for expense in expenses
        if expense["date"][:7] == selected_month
        and expense["date"] <= today.isoformat()
    ]

    # Calculate recorded spending
    total_spent = sum(
        expense["amount"]
        for expense in current_expenses
    )

    if total_spent == 0:
        return None

    average_daily = total_spent / day_of_month

    # Prepare machine learning input
    input_data = {
        "month": today.month,
        "day_of_month": day_of_month,
        "days_in_month": days_in_month,
        "remaining_days": remaining_days,
        "total_spent": total_spent,
        "average_daily": round(average_daily, 2),
        "transaction_count": len(current_expenses)
    }

    # Calculate spending by category
    for category in CATEGORIES:

        category_total = sum(
            expense["amount"]
            for expense in current_expenses
            if expense["category"] == category
        )

        column_name = (
            category.lower() + "_spending"
        )

        input_data[column_name] = category_total

    # Convert input into a DataFrame
    input_df = pd.DataFrame([input_data])

    # Match the original training feature order
    input_df = input_df[features]

    # Generate machine learning prediction
    if remaining_days == 0:

        predicted_total = total_spent

    else:

        raw_prediction = float(
            model.predict(input_df)[0]
        )

        if not math.isfinite(raw_prediction):
            return None

        predicted_total = max(
            total_spent,
            round(raw_prediction)
        )

    # Calculate financial results
    predicted_future = (
        predicted_total - total_spent
    )

    predicted_balance = (
        budget - predicted_total
    )

    predicted_percentage = (
        predicted_total / budget * 100
        if budget > 0 else 0
    )

    # Determine prediction status
    if predicted_total > budget:

        status = "danger"

        message = (
            f"The ML model estimates that you "
            f"may exceed your budget by "
            f"₩{abs(predicted_balance):,}."
        )

    elif predicted_percentage >= 80:

        status = "warning"

        message = (
            "The ML forecast is approaching "
            "your monthly budget limit."
        )

    else:

        status = "safe"

        message = (
            "The ML forecast is within "
            "your monthly budget."
        )

    # Return prediction results
    return {
        "model_name": "Linear Regression",
        "total_spent": total_spent,
        "predicted_total": predicted_total,
        "predicted_future": predicted_future,
        "predicted_balance": predicted_balance,
        "predicted_percentage": round(
            predicted_percentage, 1
        ),
        "remaining_days": remaining_days,
        "status": status,
        "message": message
    }


# Load model evaluation results
def get_model_metrics():

    if not METRICS_FILE.exists():
        return None

    with open(METRICS_FILE, "r") as file:
        return json.load(file)
