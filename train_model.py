
import pandas as pd
import numpy as np
import joblib
import json
import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# File locations
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "ml_dataset.csv"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(exist_ok=True)

# 1. Load the dataset
df = pd.read_csv(DATA_FILE)

# Exclude the final day of each month
df = df[df["remaining_days"] > 0].copy()

# 2. Define machine learning features
features = [
    "month",
    "day_of_month",
    "days_in_month",
    "remaining_days",
    "total_spent",
    "average_daily",
    "transaction_count",
    "food_spending",
    "shopping_spending",
    "transport_spending",
    "rent_spending",
    "entertainment_spending",
    "education_spending",
    "other_spending"
]

target = "final_monthly_spending"

# 3. Split data chronologically by month
months = sorted(df["year_month"].unique())

split_index = int(len(months) * 0.8)

train_months = months[:split_index]
test_months = months[split_index:]

train_data = df[
    df["year_month"].isin(train_months)
].copy()

test_data = df[
    df["year_month"].isin(test_months)
].copy()

X_train = train_data[features]
y_train = train_data[target]

X_test = test_data[features]
y_test = test_data[target]

# Verify there is no overlap
assert not set(train_months).intersection(test_months)

# 4. Train Linear Regression
model = LinearRegression()

model.fit(X_train, y_train)

# 5. Generate machine learning predictions
ml_predictions = model.predict(X_test)

# Predictions cannot be below recorded spending
ml_predictions = np.maximum(
    ml_predictions,
    test_data["total_spent"].to_numpy()
)

ml_predictions = np.rint(ml_predictions)

# 6. Generate statistical baseline predictions
statistical_predictions = np.rint(
    test_data["total_spent"]
    / test_data["day_of_month"]
    * test_data["remaining_days"]
) + test_data["total_spent"]

# 7. Evaluate both models
def evaluate_model(actual, predicted):

    mae = mean_absolute_error(actual, predicted)

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    r2 = r2_score(actual, predicted)

    return {
        "MAE": float(mae),
        "RMSE": float(rmse),
        "R2": float(r2)
    }


ml_metrics = evaluate_model(
    y_test,
    ml_predictions
)

statistical_metrics = evaluate_model(
    y_test,
    statistical_predictions
)

# 8. Calculate improvement
baseline_mae = statistical_metrics["MAE"]

if baseline_mae > 0:

    improvement = (
        (baseline_mae - ml_metrics["MAE"])
        / baseline_mae
        * 100
    )

else:
    improvement = None

# 9. Display training information
print("\nMODEL TRAINING COMPLETED!")

print("\nTraining months:", len(train_months))
print("Testing months:", len(test_months))

print("Training observations:", len(X_train))
print("Testing observations:", len(X_test))

print("\nSTATISTICAL MODEL")

for name, value in statistical_metrics.items():
    print(f"{name}: {value:,.4f}")

print("\nMACHINE LEARNING MODEL")

for name, value in ml_metrics.items():
    print(f"{name}: {value:,.4f}")

if improvement is not None:
    print(f"\nMAE improvement: {improvement:.2f}%")

# 10. Save trained model and feature names
joblib.dump(
    {
        "model": model,
        "features": features
    },
    MODEL_DIR / "spending_model.joblib"
)

# 11. Save evaluation results
results = {
    "model": "Linear Regression",
    "data_type": "Simulated",
    "training_months": len(train_months),
    "testing_months": len(test_months),
    "training_observations": len(X_train),
    "testing_observations": len(X_test),
    "statistical_model": statistical_metrics,
    "machine_learning_model": ml_metrics,
    "mae_improvement_percent": improvement
}

with open(
    MODEL_DIR / "model_metrics.json",
    "w"
) as file:

    json.dump(results, file, indent=4)

# 12. Save individual predictions
comparison = test_data[
    ["year_month", "day_of_month", "total_spent"]
].copy()

comparison["actual_spending"] = y_test.to_numpy()

comparison["statistical_prediction"] = (
    statistical_predictions.to_numpy()
)

comparison["ml_prediction"] = ml_predictions

comparison.to_csv(
    MODEL_DIR / "prediction_comparison.csv",
    index=False
)

# 13. Create model comparison chart
labels = ["MAE", "RMSE"]

stat_values = [
    statistical_metrics["MAE"],
    statistical_metrics["RMSE"]
]

ml_values = [
    ml_metrics["MAE"],
    ml_metrics["RMSE"]
]

x = np.arange(len(labels))
width = 0.35

plt.figure(figsize=(9, 6))

plt.bar(
    x - width / 2,
    stat_values,
    width,
    label="Statistical Model"
)

plt.bar(
    x + width / 2,
    ml_values,
    width,
    label="Machine Learning"
)

plt.xticks(x, labels)

plt.ylabel("Prediction Error (KRW)")

plt.title("SmartSpend Model Accuracy Comparison")

plt.legend()

plt.tight_layout()

plt.savefig(
    MODEL_DIR / "model_comparison.png",
    dpi=200
)

plt.close()

print("\nAll model files saved successfully!")
