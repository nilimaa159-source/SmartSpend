
def generate_recommendations(
    budget,
    total_spent,
    category_totals,
    prediction
):

    recommendations = []

    # 1. Check whether spending data exists

    if total_spent == 0:

        recommendations.append({
            "title": "Start tracking your expenses",
            "message": (
                "Add your daily transactions to receive "
                "personalized spending recommendations."
            ),
            "type": "info",
            "icon": "📝"
        })

        return recommendations

    # 2. Check current budget usage

    if total_spent > budget:

        overspent = total_spent - budget

        recommendations.append({
            "title": "Budget exceeded",
            "message": (
                f"You have exceeded your budget by "
                f"₩{overspent:,}. Reduce non-essential spending."
            ),
            "type": "danger",
            "icon": "🚨"
        })

    elif total_spent >= budget * 0.8:

        recommendations.append({
            "title": "Budget limit approaching",
            "message": (
                "You have used at least 80% of your "
                "monthly budget. Monitor your remaining expenses."
            ),
            "type": "warning",
            "icon": "⚠️"
        })

    # 3. Analyze future spending prediction

    if prediction and prediction["status"] != "no_data":

        predicted_total = prediction["predicted_total"]

        if predicted_total > budget:

            predicted_overspending = predicted_total - budget

            recommendations.append({
                "title": "Reduce future spending",
                "message": (
                    f"You are predicted to exceed your budget "
                    f"by ₩{predicted_overspending:,}."
                ),
                "type": "danger",
                "icon": "📉"
            })

        elif predicted_total >= budget * 0.8:

            recommendations.append({
                "title": "Monitor your spending",
                "message": (
                    "Your predicted monthly spending is "
                    "approaching your budget limit."
                ),
                "type": "warning",
                "icon": "📊"
            })

        else:

            recommendations.append({
                "title": "Good spending progress",
                "message": (
                    "Your predicted spending is within "
                    "your monthly budget."
                ),
                "type": "success",
                "icon": "🎉"
            })

    # 4. Analyze spending categories

    if category_totals:

        highest_category = max(
            category_totals,
            key=category_totals.get
        )

        highest_amount = category_totals[highest_category]

        category_percentage = (
            highest_amount / total_spent * 100
        )

        if category_percentage >= 40:

            recommendations.append({
                "title": f"Review {highest_category} expenses",
                "message": (
                    f"{highest_category} represents "
                    f"{category_percentage:.1f}% of your spending. "
                    "Review this category for possible savings "
                    "without reducing essential expenses."
                ),
                "type": "warning",
                "icon": "🛍️"
            })

        else:

            recommendations.append({
                "title": "Highest spending category",
                "message": (
                    f"Your highest spending category is "
                    f"{highest_category}, with a total of "
                    f"₩{highest_amount:,}."
                ),
                "type": "info",
                "icon": "📊"
            })

    # 5. Recommend a daily spending limit

    if prediction and prediction["remaining_days"] > 0:

        daily_limit = prediction["recommended_daily"]

        recommendations.append({
            "title": "Follow your daily spending limit",
            "message": (
                f"Try to spend no more than ₩{daily_limit:,} "
                "per day for the rest of this month."
            ),
            "type": "info",
            "icon": "💰"
        })

    # 6. Encourage responsible purchases

    recommendations.append({
        "title": "Plan before purchasing",
        "message": (
            "Use the What-If Purchase Simulator before "
            "making additional purchases."
        ),
        "type": "info",
        "icon": "🎯"
    })

    return recommendations
