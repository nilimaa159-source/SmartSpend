
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from auth import (
    register_user,
    authenticate_user
)


auth_bp = Blueprint("auth", __name__)


# Registration route
@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("home"))

    if request.method == "POST":

        name = request.form.get("name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        success, message = register_user(
            name,
            email,
            password,
            confirm_password
        )

        if success:

            flash(message, "success")

            return redirect(url_for("auth.login"))

        flash(message, "danger")

    return render_template("register.html")


# Login route
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("home"))

    if request.method == "POST":

        email = request.form.get("email", "")
        password = request.form.get("password", "")

        user = authenticate_user(email, password)

        if user:

            login_user(user)

            flash("Login successful!", "success")

            return redirect(url_for("home"))

        flash(
            "Invalid email or password.",
            "danger"
        )

    return render_template("login.html")


# Temporary protected account page
@auth_bp.route("/account")
@login_required
def account():

    return render_template("account.html")


# Logout route
@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(url_for("auth.login"))
