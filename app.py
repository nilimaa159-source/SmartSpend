
import os
import io
import csv
import sqlite3

from datetime import date
from collections import defaultdict

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    abort
)

from flask_login import (
    LoginManager,
    login_required,
    current_user
)

from flask_wtf.csrf import CSRFProtect

from database import create_database
from auth_database import upgrade_auth_database
from auth import get_user_by_id
from auth_routes import auth_bp

from user_finance import (
    get_user_budget,
    set_user_budget,
    get_user_expenses,
    get_user_monthly_data,
    add_user_expense,
    get_user_expense,
    update_user_expense,
    delete_user_expense
)

from prediction import predict_spending
from recommendations import generate_recommendations
from alerts import generate_alert

from ml_prediction import (
    predict_ml_spending,
    get_model_metrics
)

from bank_import import (
    upgrade_bank_database,
    import_bank_transactions
)


app = Flask(__name__)


# Security configuration
app.config["SECRET_KEY"] = os.environ.get(
    "SMARTSPEND_SECRET_KEY"
)

if not app.config["SECRET_KEY"]:

    raise RuntimeError(
        "SMARTSPEND_SECRET_KEY is not configured."
    )

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False

app.config["MAX_CONTENT_LENGTH"] = 3 * 1024 * 1024

app.config["WTF_CSRF_TIME_LIMIT"] = 3600

# CSRF protection
csrf = CSRFProtect(app)


# Prepare database
create_database()
upgrade_auth_database()
upgrade_bank_database()


# Flask-Login configuration
login_manager = LoginManager()

login_manager.init_app(app)

login_manager.login_view = "auth.login"

login_manager.login_message = (
    "Please sign in to access SmartSpend."
)

login_manager.login_message_category = "danger"


@login_manager.user_loader
def load_user(user_id):

    try:

        return get_user_by_id(int(user_id))

    except (ValueError, TypeError):

        return None


# Connect authentication routes
app.register_blueprint(auth_bp)


# Security response headers
@app.after_request
def add_security_headers(response):

    response.headers["X-Content-Type-Options"] = "nosniff"

    response.headers["X-Frame-Options"] = "DENY"

    response.headers["Referrer-Policy"] = "no-referrer"

    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, private"
    )

    return response

# Personal dashboard
@app.route("/")
@login_required
def home():

    user_id = current_user.id

    current_month = date.today().strftime("%Y-%m")

    selected_month = request.args.get(
        "month", current_month
    )

    try:

        selected_month = date.fromisoformat(
            selected_month + "-01"
        ).strftime("%Y-%m")

    except ValueError:

        selected_month = current_month

    # Personal financial records
    budget = get_user_budget(user_id)

    expenses = get_user_expenses(
        user_id, selected_month
    )

    monthly_data = get_user_monthly_data(user_id)

    total_spent = sum(
        expense["amount"]
        for expense in expenses
    )

    remaining = budget - total_spent

    percentage = (
        total_spent / budget * 100
        if budget > 0 else 0
    )

    # Category analytics
    category_totals = defaultdict(int)

    for expense in expenses:

        category_totals[
            expense["category"]
        ] += expense["amount"]

    category_labels = list(
        category_totals.keys()
    )

    category_values = list(
        category_totals.values()
    )

    if category_totals:

        highest_category = max(
            category_totals,
            key=category_totals.get
        )

        highest_amount = category_totals[
            highest_category
        ]

    else:

        highest_category = "No expenses"
        highest_amount = 0

    # Monthly spending analytics
    monthly_totals = {
        row["month"]: row["total"]
        for row in monthly_data
    }

    selected_date = date.fromisoformat(
        selected_month + "-01"
    )

    month_labels = []
    month_values = []

    for i in range(5, -1, -1):

        month_number = (
            selected_date.year * 12
            + selected_date.month - 1 - i
        )

        year, month_index = divmod(
            month_number, 12
        )

        month_date = date(
            year, month_index + 1, 1
        )

        month_key = month_date.strftime("%Y-%m")

        month_labels.append(
            month_date.strftime("%b %Y")
        )

        month_values.append(
            monthly_totals.get(month_key, 0)
        )

    # Statistical prediction
    spending_to_date = sum(
        expense["amount"]
        for expense in expenses
        if expense["date"] <= date.today().isoformat()
    )

    prediction = predict_spending(
        budget,
        spending_to_date,
        selected_month
    )

    # Smart recommendations
    recommendations = generate_recommendations(
        budget,
        total_spent,
        category_totals,
        prediction
    )

    # Predictive budget alerts
    budget_alert = generate_alert(
        budget,
        total_spent,
        prediction
    )

    # Machine learning prediction
    ml_prediction = predict_ml_spending(
        budget,
        expenses,
        selected_month
    )

    model_metrics = get_model_metrics()

    return render_template(
        "index.html",
        budget=budget,
        total_spent=total_spent,
        remaining=remaining,
        percentage=round(percentage, 1),
        expenses=expenses,
        selected_month=selected_month,
        current_month=current_month,
        category_labels=category_labels,
        category_values=category_values,
        highest_category=highest_category,
        highest_amount=highest_amount,
        month_labels=month_labels,
        month_values=month_values,
        prediction=prediction,
        recommendations=recommendations,
        budget_alert=budget_alert,
        ml_prediction=ml_prediction,
        model_metrics=model_metrics
    )


# Set personal budget
@app.route("/set_budget", methods=["POST"])
@login_required
def set_budget():

    try:

        amount = int(request.form["amount"])

    except (ValueError, KeyError):

        abort(400)

    if not set_user_budget(
        current_user.id, amount
    ):

        abort(400)

    return redirect(url_for("home"))


# Add personal expense
@app.route("/add_expense", methods=["POST"])
@login_required
def add_expense():

    category = request.form.get(
        "category", "Other"
    )

    merchant = request.form.get(
        "merchant", ""
    ).strip()

    description = request.form.get(
        "description", ""
    ).strip()

    expense_date = (
        request.form.get("date")
        or date.today().isoformat()
    )

    try:

        amount = int(request.form["amount"])

        expense_date = date.fromisoformat(
            expense_date
        ).isoformat()

    except (ValueError, KeyError):

        abort(400)

    success = add_user_expense(
        current_user.id,
        category,
        amount,
        merchant,
        description,
        expense_date
    )

    if not success:

        abort(400)

    return redirect(url_for("home"))


# Edit personal expense
@app.route(
    "/edit_expense/<int:id>",
    methods=["GET", "POST"]
)
@login_required
def edit_expense(id):

    expense = get_user_expense(
        current_user.id, id
    )

    if expense is None:

        abort(404)

    if request.method == "POST":

        try:

            amount = int(request.form["amount"])

            expense_date = date.fromisoformat(
                request.form["date"]
            ).isoformat()

        except (ValueError, KeyError):

            abort(400)

        success = update_user_expense(
            current_user.id,
            id,
            request.form.get("category", "Other"),
            amount,
            request.form.get("merchant", "").strip(),
            request.form.get("description", "").strip(),
            expense_date
        )

        if not success:

            abort(400)

        return redirect(url_for("home"))

    return render_template(
        "edit.html",
        expense=expense
    )


# Delete personal expense
@app.route(
    "/delete_expense/<int:id>",
    methods=["POST"]
)
@login_required
def delete_expense(id):

    success = delete_user_expense(
        current_user.id, id
    )

    if not success:

        abort(404)

    return redirect(url_for("home"))


# Import personal bank transactions
@app.route("/import_bank", methods=["POST"])
@login_required
def import_bank():

    uploaded_file = request.files.get(
        "bank_file"
    )

    if not uploaded_file or not uploaded_file.filename:

        return redirect(
            url_for("home", import_error="no_file")
        )

    if not uploaded_file.filename.lower().endswith(".csv"):

        return redirect(
            url_for("home", import_error="invalid_format")
        )

    try:

        file_content = uploaded_file.read(
            2 * 1024 * 1024 + 1
        )

        if len(file_content) > 2 * 1024 * 1024:

            return redirect(
                url_for("home", import_error="file_size")
            )

        decoded_content = file_content.decode(
            "utf-8-sig"
        )

        csv_file = io.StringIO(decoded_content)

        results = import_bank_transactions(
            csv_file,
            current_user.id
        )

        return redirect(
            url_for(
                "home",
                imported=results["imported"],
                duplicates=results["duplicates"],
                invalid=results["invalid"],
                import_total=results["total"]
            )
        )

    except (ValueError, UnicodeDecodeError, csv.Error):

        return redirect(
            url_for("home", import_error="invalid_csv")
        )

    except sqlite3.Error:

        app.logger.exception("Bank import failed")

        return redirect(
            url_for("home", import_error="database_error")
        )


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False
    )
