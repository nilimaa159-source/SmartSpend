
def generate_alert(budget, total_spent, prediction):

    # Calculate current budget usage
    percentage = (
        total_spent / budget * 100
        if budget > 0 else 0
    )

    # 1. Check whether spending data exists

    if total_spent == 0:

        return {
            "title": "Start Tracking Your Expenses",
            "message": (
                "Add your daily expenses to receive "
                "personalized budget alerts."
            ),
            "type": "info",
            "icon": "📝"
        }

    # 2. Check whether the budget is exceeded

    if total_spent > budget:

        overspent = total_spent - budget

        return {
            "title": "Budget Exceeded",
            "message": (
                f"You have exceeded your monthly "
                f"budget by ₩{overspent:,}."
            ),
            "type": "danger",
            "icon": "🚨"
        }

    # 3. Check predicted future overspending

    if prediction and prediction["status"] != "no_data":

        predicted_total = prediction["predicted_total"]

        if predicted_total > budget:

            predicted_overspending = (
                predicted_total - budget
            )

            return {
                "title": "Predicted Overspending",
                "message": (
                    f"At your current spending rate, "
                    f"you may exceed your budget by "
                    f"₩{predicted_overspending:,} "
                    "this month."
                ),
                "type": "prediction",
                "icon": "📈"
            }

    # 4. Check current budget usage

    if percentage >= 80:

        return {
            "title": "Budget Limit Approaching",
            "message": (
                f"You have used {percentage:.1f}% "
                "of your monthly budget. "
                "Monitor your remaining expenses."
            ),
            "type": "warning",
            "icon": "⚠️"
        }

    # 5. Check predicted budget usage

    if prediction and prediction["status"] != "no_data":

        if prediction["predicted_percentage"] >= 80:

            return {
                "title": "Predicted Budget Warning",
                "message": (
                    "Your predicted monthly spending "
                    "is approaching your budget limit."
                ),
                "type": "warning",
                "icon": "⚠️"
            }

        return {
            "title": "Your Budget Is on Track",
            "message": (
                "Based on your current spending rate, "
                "you are predicted to stay within "
                "your monthly budget."
            ),
            "type": "success",
            "icon": "✅"
        }

    # 6. Default alert

    return {
        "title": "Within Monthly Budget",
        "message": (
            f"You have used {percentage:.1f}% "
            "of your monthly budget."
        ),
        "type": "success",
        "icon": "✅"
    }
