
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

    donor_id = session["user_id"]

    stats = {
        "total": 0,
        "available": 0,
        "accepted": 0
    }

    recent_donations = []
    message = None

    try:
        cursor = mysql.connection.cursor()

        # Get donation statistics
        cursor.execute(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(status = 'available'), 0) AS available,
                COALESCE(SUM(status = 'accepted'), 0) AS accepted
            FROM donations
            WHERE donor_id = %s
            """,
            (donor_id,)
        )

        stats = cursor.fetchone()

        # Get the five most recent donations
        cursor.execute(
            """
            SELECT
                id,
                food_name,
                quantity,
                preparation_time,
                safe_consumption_deadline,
                status,
                created_at
            FROM donations
            WHERE donor_id = %s
            ORDER BY created_at DESC
            LIMIT 5
            """,
            (donor_id,)
        )

        recent_donations = cursor.fetchall()
        cursor.close()

    except Exception:
        app.logger.exception("Donor dashboard loading failed")
        message = "Unable to load donation information. Please try again."

    return render_template(
        "dashboard.html",
        role="Donor",
        stats=stats,
        recent_donations=recent_donations,
        message=message
    )


@app.route("/donor/add-donation", methods=["GET", "POST"])
@role_required("donor")
def add_donation():

    message = None

    if request.method == "POST":

        food_name = request.form.get("food_name", "").strip()
        quantity = request.form.get("quantity", "").strip()
        preparation_time = request.form.get("preparation_time", "").strip()
        pickup_location = request.form.get("pickup_location", "").strip()
        safe_consumption_deadline = request.form.get(
            "safe_consumption_deadline", ""
        ).strip()
        description = request.form.get("description", "").strip()

        if not all([
            food_name,
            quantity,
            preparation_time,
            pickup_location,
            safe_consumption_deadline
        ]):
            message = "Please fill in all required fields."

        elif len(food_name) > 150 or len(quantity) > 100:
            message = "Food name or quantity is too long."

        else:
            try:
                from datetime import datetime

                prepared_at = datetime.fromisoformat(preparation_time)
                deadline = datetime.fromisoformat(
                    safe_consumption_deadline
                )

                if deadline <= prepared_at:
                    message = "The consumption deadline must be after preparation time."

                else:
                    cursor = mysql.connection.cursor()

                    cursor.execute(
                        """
                        INSERT INTO donations
                        (
                            donor_id,
                            food_name,
                            quantity,
                            preparation_time,
                            pickup_location,
                            safe_consumption_deadline,
                            description,
                            status
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, 'available')
                        """,
                        (
                            session["user_id"],
                            food_name,
                            quantity,
                            prepared_at,
                            pickup_location,
                            deadline,
                            description
                        )
                    )

                    mysql.connection.commit()
                    cursor.close()

                    return redirect(url_for("donor_dashboard"))

            except ValueError:
                message = "Please enter valid date and time values."

            except Exception:
                mysql.connection.rollback()
                app.logger.exception("Donation submission failed")
                message = "Unable to submit donation. Please try again."

    return render_template("add_donation.html", message=message)



@app.route("/ngo/dashboard")
@role_required("ngo")
def ngo_dashboard():

    available_donations = []
    message = None

    try:
        cursor = mysql.connection.cursor()

        cursor.execute(
            """
            SELECT
                d.id,
                d.food_name,
                d.quantity,
                d.preparation_time,
                d.pickup_location,
                d.safe_consumption_deadline,
                d.description,
                d.created_at,
                u.full_name AS donor_name,
                u.organization_name AS donor_organization
            FROM donations d
            JOIN users u ON d.donor_id = u.id
            WHERE d.status = 'available'
              AND d.safe_consumption_deadline > NOW()
            ORDER BY d.created_at DESC
            """
        )

        available_donations = cursor.fetchall()
        cursor.close()

    except Exception:
        app.logger.exception("NGO dashboard loading failed")
        message = "Unable to load available donations. Please try again."

    return render_template(
        "dashboard.html",
        role="NGO",
        available_donations=available_donations,
        message=message
    )

@app.route(
    "/ngo/donation/<int:donation_id>/<action>",
    methods=["POST"]
)
@role_required("ngo")
def manage_donation(donation_id, action):

    if action not in ["accept", "reject"]:
        return "Invalid action.", 400

    try:
        cursor = mysql.connection.cursor()

        if action == "accept":
            new_status = "accepted"
        else:
            new_status = "rejected"

        cursor.execute(
            """
            UPDATE donations
            SET status = %s,
                ngo_id = %s
            WHERE id = %s
              AND status = 'available'
              AND safe_consumption_deadline > NOW()
            """,
            (
                new_status,
                session["user_id"],
                donation_id
            )
        )

        if cursor.rowcount == 1:
            mysql.connection.commit()
        else:
            mysql.connection.rollback()

        cursor.close()

    except Exception:
        mysql.connection.rollback()
        app.logger.exception("Donation management failed")

    return redirect(url_for("ngo_dashboard"))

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
