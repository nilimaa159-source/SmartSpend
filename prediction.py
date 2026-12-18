
from datetime import date
import calendar


def predict_spending(budget, total_spent, selected_month):

    today = date.today()

    if selected_month != today.strftime("%Y-%m"):
        return None

    year, month = map(int, selected_month.split("-"))

    total_days = calendar.monthrange(year, month)[1]

    elapsed_days = today.day
    remaining_days = total_days - elapsed_days

    average_daily = total_spent / elapsed_days

    predicted_future = round(
        average_daily * remaining_days
    )

    predicted_total = total_spent + predicted_future

    predicted_balance = budget - predicted_total

    predicted_percentage = (
        predicted_total / budget * 100
        if budget > 0 else 0
    )

    recommended_daily = (
        max(0, (budget - total_spent) // remaining_days)
        if remaining_days > 0 else 0
    )

    if total_spent == 0:

        status = "no_data"
        message = "No spending has been recorded yet."

    elif predicted_total > budget:

        status = "danger"
        message = (
            "Warning! You may exceed your budget by ₩"
            + format(abs(predicted_balance), ",")
        )

    elif predicted_total >= budget * 0.8:

        status = "warning"
        message = (
            "Caution! Your predicted spending is "
            "approaching your budget limit."
        )

    else:

        status = "safe"
        message = (
            "You are predicted to stay within your budget."
        )

    return {
        "total_days": total_days,
        "elapsed_days": elapsed_days,
        "remaining_days": remaining_days,
        "average_daily": round(average_daily),
        "predicted_future": predicted_future,
        "predicted_total": predicted_total,
        "predicted_balance": predicted_balance,
        "predicted_percentage": round(predicted_percentage, 1),
        "recommended_daily": recommended_daily,
        "status": status,
        "message": message
    }
