import os
import sqlite3
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

app = Flask(__name__)

# Flask Secret Key
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-key-change-before-deployment"
)

# DATABASE CONNECTION
def get_db_connection():
    connection = sqlite3.connect("tickets.db")
    connection.row_factory = sqlite3.Row
    return connection

# LOGIN REQUIRED
def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in first.")
            return redirect(url_for("signin"))

        return route_function(*args, **kwargs)

    return wrapper

# ADMIN REQUIRED
def admin_required(route_function):
    @wraps(route_function)
    @login_required
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("You are not authorized to access that page.")
            return redirect(url_for("dashboard"))

        return route_function(*args, **kwargs)

    return wrapper

# HOME PAGE
@app.route("/")
def home():
    if "user_id" in session:
        if session.get("role") == "admin":
            return redirect(url_for("admin_dashboard"))

        return redirect(url_for("dashboard"))

    return render_template("index.html")

# USER SIGNUP
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.")
            return redirect(url_for("signup"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("signup"))

        connection = get_db_connection()

        try:
            connection.execute("""
                INSERT INTO users (name, email, password_hash)
                VALUES (?, ?, ?)
            """, (
                name,
                email,
                generate_password_hash(password)
            ))

            connection.commit()

            flash("Account created successfully! Please sign in.")
            return redirect(url_for("signin"))

        except sqlite3.IntegrityError:
            flash("This email is already registered.")
            return redirect(url_for("signup"))

        finally:
            connection.close()

    return render_template("signup.html")

# USER SIGNIN
@app.route("/signin", methods=["GET", "POST"])
def signin():
    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        try:
            user = connection.execute("""
                SELECT * FROM users WHERE email = ?
            """, (email,)).fetchone()

        finally:
            connection.close()

        if user and check_password_hash(
            user["password_hash"], password
        ):

            session.clear()

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["role"] = user["role"] or "user"

            if session["role"] == "admin":
                return redirect(url_for("admin_dashboard"))

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("signin.html")

# USER DASHBOARD
@app.route("/dashboard")
@login_required
def dashboard():

    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    connection = get_db_connection()

    try:
        tickets = connection.execute("""
            SELECT * FROM tickets
            WHERE user_id = ?
            ORDER BY id DESC
        """, (session["user_id"],)).fetchall()

    finally:
        connection.close()

    return render_template(
        "dashboard.html",
        tickets=tickets
    )

# CREATE SUPPORT TICKET
@app.route("/create-ticket", methods=["POST"])
@login_required
def create_ticket():

    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    category = request.form.get("category", "").strip()
    priority = request.form.get("priority", "").strip()
    description = request.form.get("description", "").strip()

    allowed_categories = [
        "Hardware",
        "Software",
        "Network",
        "Login / Access Issue",
        "Email Issue"
    ]

    allowed_priorities = [
        "Low",
        "Medium",
        "High"
    ]

    if category not in allowed_categories:
        flash("Please select a valid category.")
        return redirect(url_for("dashboard"))

    if priority not in allowed_priorities:
        flash("Please select a valid priority.")
        return redirect(url_for("dashboard"))

    if not description:
        flash("Please describe your issue.")
        return redirect(url_for("dashboard"))

    connection = get_db_connection()

    try:
        user = connection.execute("""
            SELECT name, email FROM users
            WHERE id = ?
        """, (session["user_id"],)).fetchone()

        if user is None:
            session.clear()
            flash("Please sign in again.")
            return redirect(url_for("signin"))

        connection.execute("""
            INSERT INTO tickets
            (
                employee_name,
                email,
                category,
                priority,
                description,
                user_id
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user["name"],
            user["email"],
            category,
            priority,
            description,
            session["user_id"]
        ))

        connection.commit()

    finally:
        connection.close()

    flash("Your support ticket was submitted successfully!")

    return redirect(url_for("dashboard"))

# SUPPORT EXECUTIVE DASHBOARD
@app.route("/admin-dashboard")
@admin_required
def admin_dashboard():

    connection = get_db_connection()

    try:
        tickets = connection.execute("""
            SELECT * FROM tickets
            ORDER BY id DESC
        """).fetchall()

    finally:
        connection.close()

    return render_template(
        "admin_dashboard.html",
        tickets=tickets
    )

# SUPPORT EXECUTIVE UPDATES TICKET
@app.route("/update-ticket/<int:ticket_id>", methods=["POST"])
@admin_required
def update_ticket(ticket_id):

    status = request.form.get("status", "").strip()

    resolution_note = request.form.get(
        "resolution_note", ""
    ).strip()

    resolved_by = request.form.get(
        "resolved_by", ""
    ).strip()

    allowed_statuses = [
        "Open",
        "In Progress",
        "Resolved"
    ]

    if status not in allowed_statuses:
        flash("Invalid ticket status.")
        return redirect(url_for("admin_dashboard"))

    if status == "Resolved" and (
        not resolution_note or not resolved_by
    ):
        flash("Add a resolution explanation and executive name.")
        return redirect(url_for("admin_dashboard"))

    connection = get_db_connection()

    try:
        ticket = connection.execute("""
            SELECT id FROM tickets
            WHERE id = ?
        """, (ticket_id,)).fetchone()

        if ticket is None:
            flash("Ticket not found.")
            return redirect(url_for("admin_dashboard"))

        if status == "Resolved":

            connection.execute("""
                UPDATE tickets
                SET status = ?,
                    resolution_note = ?,
                    resolved_by = ?,
                    resolved_at = CURRENT_TIMESTAMP,
                    verification_status = 'Pending',
                    user_feedback = NULL
                WHERE id = ?
            """, (
                status,
                resolution_note,
                resolved_by,
                ticket_id
            ))

        else:

            connection.execute("""
                UPDATE tickets
                SET status = ?,
                    resolution_note = ?,
                    resolved_by = ?
                WHERE id = ?
            """, (
                status,
                resolution_note,
                resolved_by,
                ticket_id
            ))

        connection.commit()

    finally:
        connection.close()

    flash("Ticket updated successfully!")

    return redirect(url_for("admin_dashboard"))

# USER VERIFIES TICKET RESOLUTION
@app.route("/verify-ticket/<int:ticket_id>", methods=["POST"])
@login_required
def verify_ticket(ticket_id):

    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    feedback = request.form.get("feedback", "").strip()

    allowed_feedback = [
        "Issue Resolved",
        "Issue Not Resolved"
    ]

    if feedback not in allowed_feedback:
        flash("Please select a valid verification option.")
        return redirect(url_for("dashboard"))

    connection = get_db_connection()

    try:
        ticket = connection.execute("""
            SELECT id, status FROM tickets
            WHERE id = ? AND user_id = ?
        """, (
            ticket_id,
            session["user_id"]
        )).fetchone()

        if ticket is None or ticket["status"] != "Resolved":
            flash("This ticket cannot be verified.")
            return redirect(url_for("dashboard"))

        if feedback == "Issue Resolved":

            verification_status = "Verified"
            new_status = "Resolved"

        else:

            verification_status = "Rejected"
            new_status = "Open"

        connection.execute("""
            UPDATE tickets
            SET verification_status = ?,
                user_feedback = ?,
                status = ?
            WHERE id = ? AND user_id = ?
        """, (
            verification_status,
            feedback,
            new_status,
            ticket_id,
            session["user_id"]
        ))

        connection.commit()

    finally:
        connection.close()

    flash("Your ticket verification response was submitted.")

    return redirect(url_for("dashboard"))

# LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out.")

    return redirect(url_for("signin"))

# RUN APPLICATION
if __name__ == "__main__":
    app.run(debug=True)
