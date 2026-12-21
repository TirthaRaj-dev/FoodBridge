
import os
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session
)
from flask_mysqldb import MySQL
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

app = Flask(__name__)

# Configuration
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY is missing from .env")

app.config["MYSQL_HOST"] = os.getenv("DB_HOST", "localhost")
app.config["MYSQL_USER"] = os.getenv("DB_USER", "root")
app.config["MYSQL_PASSWORD"] = os.getenv("DB_PASSWORD")
app.config["MYSQL_DB"] = os.getenv("DB_NAME", "foodbridge")
app.config["MYSQL_CURSORCLASS"] = "DictCursor"

mysql = MySQL(app)


# Protect pages that require login
def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


# Protect pages according to user role
def role_required(required_role):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))

            if session.get("role") != required_role:
                return "Access denied: You do not have permission.", 403

            return function(*args, **kwargs)
        return wrapper
    return decorator


@app.route("/")
def home():
    return render_template("index.html")


# USER REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():

    message = None
    role = request.args.get("role", "donor").lower()

    if role not in ["donor", "ngo"]:
        role = "donor"

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        role = request.form.get("role", "").strip().lower()
        organization_name = request.form.get("organization_name", "").strip()
        address = request.form.get("address", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Validate required information
        if not all([full_name, email, password, confirm_password]):
            message = "Please fill in all required fields."

        elif role not in ["donor", "ngo"]:
            message = "Invalid registration role."

        elif len(password) < 8:
            message = "Password must contain at least 8 characters."

        elif password != confirm_password:
            message = "Passwords do not match."

        elif not request.form.get("terms"):
            message = "Please accept the terms and conditions."

        else:
            try:
                cursor = mysql.connection.cursor()

                cursor.execute(
                    "SELECT id FROM users WHERE email = %s",
                    (email,)
                )

                existing_user = cursor.fetchone()

                if existing_user:
                    message = "This email is already registered."

                else:
                    password_hash = generate_password_hash(password)

                    cursor.execute(
                        """
                        INSERT INTO users
                        (full_name, email, phone, role,
                         organization_name, address, password_hash)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            full_name,
                            email,
                            phone,
                            role,
                            organization_name,
                            address,
                            password_hash
                        )
                    )

                    mysql.connection.commit()
                    message = "Registration successful! Please log in."

                cursor.close()

            except Exception:
                mysql.connection.rollback()
                app.logger.exception("Registration failed")
                message = "Something went wrong. Please try again."

    return render_template(
        "register.html",
        role=role,
        message=message
    )


# USER LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    message = None

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            message = "Please enter your email and password."

        else:
            try:
                cursor = mysql.connection.cursor()

                cursor.execute(
                    """
                    SELECT id, full_name, email, role, password_hash
                    FROM users
                    WHERE email = %s
                    """,
                    (email,)
                )

                user = cursor.fetchone()
                cursor.close()

                if user and check_password_hash(
                    user["password_hash"], password
                ):

                    session.clear()
                    session["user_id"] = user["id"]
                    session["user_name"] = user["full_name"]
                    session["role"] = user["role"]

                    return redirect(url_for("dashboard"))

                message = "Invalid email or password."

            except Exception:
                app.logger.exception("Login failed")
                message = "Unable to log in. Please try again."

    return render_template("login.html", message=message)


# ROLE-BASED DASHBOARD
@app.route("/dashboard")
@login_required
def dashboard():

    role = session.get("role")

    if role == "donor":
        return redirect(url_for("donor_dashboard"))

    elif role == "ngo":
        return redirect(url_for("ngo_dashboard"))

    elif role == "admin":
        return redirect(url_for("admin_dashboard"))

    session.clear()
    return redirect(url_for("login"))


@app.route("/donor/dashboard")
@role_required("donor")
def donor_dashboard():
    return render_template("dashboard.html", role="Donor")


@app.route("/ngo/dashboard")
@role_required("ngo")
def ngo_dashboard():
    return render_template("dashboard.html", role="NGO")


@app.route("/admin/dashboard")
@role_required("admin")
def admin_dashboard():
    return render_template("dashboard.html", role="Admin")


# USER LOGOUT
@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))


# DATABASE CONNECTION TEST
@app.route("/db-check")
def db_check():

    try:
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT DATABASE() AS database_name")
        result = cursor.fetchone()
        cursor.close()

        return f"Database connected successfully: {result['database_name']}"

    except Exception:
        app.logger.exception("Database connection test failed")
        return "Database connection failed. Check the Flask terminal.", 500


if __name__ == "__main__":
    app.run(debug=True)
