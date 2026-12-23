
import os
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, g
)
from flask_mysqldb import MySQL
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

app = Flask(__name__)

# Configuration
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY is missing from environment variables")

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    # PostgreSQL connection for Render
    def get_db_connection():
        if "pg_connection" not in g:
            connection_url = DATABASE_URL.replace(
                "postgres://", "postgresql://", 1
            )
            g.pg_connection = psycopg.connect(
                connection_url,
                row_factory=dict_row
            )

        return g.pg_connection

    @app.teardown_appcontext
    def close_db_connection(exception=None):
        connection = g.pop("pg_connection", None)

        if connection is not None:
            connection.close()

else:
    # Existing MySQL connection for local development
    app.config["MYSQL_HOST"] = os.getenv("DB_HOST", "localhost")
    app.config["MYSQL_USER"] = os.getenv("DB_USER", "root")
    app.config["MYSQL_PASSWORD"] = os.getenv("DB_PASSWORD")
    app.config["MYSQL_DB"] = os.getenv("DB_NAME", "foodbridge")
    app.config["MYSQL_CURSORCLASS"] = "DictCursor"

    mysql = MySQL(app)

    def get_db_connection():
        return mysql.connection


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
                cursor = get_db_connection().cursor()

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

                    get_db_connection().commit()
                    message = "Registration successful! Please log in."

                cursor.close()

            except Exception:
                get_db_connection().rollback()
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
                cursor = get_db_connection().cursor()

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




# DONOR DASHBOARD
@app.route("/donor/dashboard")
@role_required("donor")
def donor_dashboard():
    donor_id = session["user_id"]
    stats = {
        "total": 0,
        "pending": 0,
        "accepted": 0,
        "collected": 0,
        "completed": 0,
        "rejected": 0
    }
    recent_donations = []
    message = None

    try:
        cursor = get_db_connection().cursor()
        cursor.execute(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END), 0) AS pending,
COALESCE(SUM(CASE WHEN status = 'accepted' THEN 1 ELSE 0 END), 0) AS accepted,
COALESCE(SUM(CASE WHEN status = 'collected' THEN 1 ELSE 0 END), 0) AS collected,
COALESCE(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END), 0) AS completed,
COALESCE(SUM(CASE WHEN status = 'rejected' THEN 1 ELSE 0 END), 0) AS rejected
            FROM donations
            WHERE donor_id = %s
            """,
            (donor_id,)
        )
        stats = cursor.fetchone()

        cursor.execute(
            """
            SELECT id, food_name, quantity, preparation_time,
                   safe_consumption_deadline, status, pickup_location,
                   pickup_latitude, pickup_longitude, created_at
            FROM donations
            WHERE donor_id = %s
            ORDER BY created_at DESC
            LIMIT 10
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


# CREATE FOOD DONATION
@app.route("/donor/add-donation", methods=["GET", "POST"])
@role_required("donor")
def add_donation():
    message = None

    if request.method == "POST":
        food_name = request.form.get("food_name", "").strip()
        quantity = request.form.get("quantity", "").strip()
        preparation_time = request.form.get("preparation_time", "").strip()
        pickup_location = request.form.get("pickup_location", "").strip()
        latitude_value = request.form.get("pickup_latitude", "").strip()
        longitude_value = request.form.get("pickup_longitude", "").strip()
        safe_consumption_deadline = request.form.get(
            "safe_consumption_deadline", ""
        ).strip()
        description = request.form.get("description", "").strip()

        if not all([
            food_name, quantity, preparation_time, pickup_location,
            latitude_value, longitude_value, safe_consumption_deadline
        ]):
            message = "Please complete all required fields and select a pickup point on the map."
        elif len(food_name) > 150 or len(quantity) > 100:
            message = "Food name or quantity is too long."
        else:
            try:
                from datetime import datetime

                prepared_at = datetime.fromisoformat(preparation_time)
                deadline = datetime.fromisoformat(safe_consumption_deadline)
                pickup_latitude = float(latitude_value)
                pickup_longitude = float(longitude_value)

                if not (-90 <= pickup_latitude <= 90 and
                        -180 <= pickup_longitude <= 180):
                    message = "Please select a valid pickup location on the map."
                elif deadline <= prepared_at:
                    message = (
                        "The consumption deadline must be after preparation time."
                    )
                else:
                    cursor = get_db_connection().cursor()
                    cursor.execute(
                        """
                        INSERT INTO donations
                            (donor_id, food_name, quantity, preparation_time,
                             pickup_location, pickup_latitude, pickup_longitude,
                             safe_consumption_deadline, description, status)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'pending')
                        """,
                        (
                            session["user_id"], food_name, quantity,
                            prepared_at, pickup_location, pickup_latitude,
                            pickup_longitude, deadline, description
                        )
                    )
                    get_db_connection().commit()
                    cursor.close()
                    return redirect(url_for("donor_dashboard"))

            except ValueError:
                message = "Please enter valid date, time, and map location values."
            except Exception:
                get_db_connection().rollback()
                app.logger.exception("Donation submission failed")
                message = "Unable to submit donation. Please try again."

    return render_template("add_donation.html", message=message)


# NGO DASHBOARD
@app.route("/ngo/dashboard")
@role_required("ngo")
def ngo_dashboard():
    pending_donations = []
    my_donations = []
    message = None

    try:
        cursor = get_db_connection().cursor()

        cursor.execute(
            """
            SELECT d.id, d.food_name, d.quantity, d.preparation_time,
                   d.pickup_location, d.safe_consumption_deadline,
                   d.description, d.created_at, d.pickup_latitude,
                   d.pickup_longitude, u.full_name AS donor_name,
                   u.organization_name AS donor_organization
            FROM donations d
            JOIN users u ON d.donor_id = u.id
            WHERE d.status = 'pending'
              AND d.safe_consumption_deadline > NOW()
            ORDER BY d.created_at DESC
            """
        )
        pending_donations = cursor.fetchall()

        cursor.execute(
            """
            SELECT d.id, d.food_name, d.quantity, d.preparation_time,
                   d.pickup_location, d.safe_consumption_deadline,
                   d.status, d.pickup_latitude, d.pickup_longitude,
                   u.full_name AS donor_name,
                   u.organization_name AS donor_organization
            FROM donations d
            JOIN users u ON d.donor_id = u.id
            WHERE d.ngo_id = %s
              AND d.status IN ('accepted', 'collected', 'completed')
            ORDER BY d.updated_at DESC
            """,
            (session["user_id"],)
        )
        my_donations = cursor.fetchall()
        cursor.close()

    except Exception:
        app.logger.exception("NGO dashboard loading failed")
        message = "Unable to load donation information. Please try again."

    return render_template(
        "dashboard.html",
        role="NGO",
        pending_donations=pending_donations,
        my_donations=my_donations,
        message=message
    )


# NGO ACCEPT OR REJECT
@app.route(
    "/ngo/donation/<int:donation_id>/<action>",
    methods=["POST"]
)
@role_required("ngo")
def manage_donation(donation_id, action):
    if action not in ["accept", "reject"]:
        return "Invalid action.", 400

    new_status = "accepted" if action == "accept" else "rejected"

    try:
        cursor = get_db_connection().cursor()
        cursor.execute(
            """
            UPDATE donations
            SET status = %s, ngo_id = %s
            WHERE id = %s
              AND status = 'pending'
              AND safe_consumption_deadline > NOW()
            """,
            (new_status, session["user_id"], donation_id)
        )

        if cursor.rowcount == 1:
            get_db_connection().commit()
        else:
            get_db_connection().rollback()

        cursor.close()

    except Exception:
        get_db_connection().rollback()
        app.logger.exception("Donation management failed")

    return redirect(url_for("ngo_dashboard"))


# NGO UPDATE: ACCEPTED -> COLLECTED -> COMPLETED
@app.route(
    "/ngo/donation/<int:donation_id>/update-status",
    methods=["POST"]
)
@role_required("ngo")
def update_donation_status(donation_id):
    new_status = request.form.get("status", "").strip()
    allowed_transitions = {
        "collected": "accepted",
        "completed": "collected"
    }

    if new_status not in allowed_transitions:
        return "Invalid status.", 400

    previous_status = allowed_transitions[new_status]

    try:
        cursor = get_db_connection().cursor()
        cursor.execute(
            """
            UPDATE donations
            SET status = %s
            WHERE id = %s
              AND ngo_id = %s
              AND status = %s
            """,
            (
                new_status,
                donation_id,
                session["user_id"],
                previous_status
            )
        )

        if cursor.rowcount == 1:
            get_db_connection().commit()
        else:
            get_db_connection().rollback()

        cursor.close()

    except Exception:
        get_db_connection().rollback()
        app.logger.exception("Donation status update failed")

    return redirect(url_for("ngo_dashboard"))


# ADMIN DASHBOARD
@app.route("/admin/dashboard")
@role_required("admin")
def admin_dashboard():
    stats = {
        "total_users": 0,
        "total_donors": 0,
        "total_ngos": 0,
        "total_donations": 0,
        "pending": 0,
        "accepted": 0,
        "collected": 0,
        "completed": 0,
        "rejected": 0
    }
    recent_donations = []
    message = None

    try:
        cursor = get_db_connection().cursor()
        cursor.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM users) AS total_users,
                (SELECT COUNT(*) FROM users WHERE role = 'donor') AS total_donors,
                (SELECT COUNT(*) FROM users WHERE role = 'ngo') AS total_ngos,
                COUNT(*) AS total_donations,
                COALESCE(SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END), 0) AS pending,
COALESCE(SUM(CASE WHEN status = 'accepted' THEN 1 ELSE 0 END), 0) AS accepted,
COALESCE(SUM(CASE WHEN status = 'collected' THEN 1 ELSE 0 END), 0) AS collected,
COALESCE(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END), 0) AS completed,
COALESCE(SUM(CASE WHEN status = 'rejected' THEN 1 ELSE 0 END), 0) AS rejected
            FROM donations
            """
        )
        stats = cursor.fetchone()

        cursor.execute(
            """
            SELECT d.id, d.food_name, d.quantity, d.status,
                   d.pickup_location, d.created_at,
                   donor.full_name AS donor_name,
                   ngo.full_name AS ngo_name
            FROM donations d
            JOIN users donor ON d.donor_id = donor.id
            LEFT JOIN users ngo ON d.ngo_id = ngo.id
            ORDER BY d.created_at DESC
            LIMIT 10
            """
        )
        recent_donations = cursor.fetchall()
        cursor.close()

    except Exception:
        app.logger.exception("Admin dashboard loading failed")
        message = "Unable to load admin statistics. Please try again."

    return render_template(
        "dashboard.html",
        role="Admin",
        stats=stats,
        recent_donations=recent_donations,
        message=message
    )


# USER LOGOUT
@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)

