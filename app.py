from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from datetime import datetime
from functools import wraps

app = Flask(__name__)

# Change this before making the website public
app.secret_key = "CHANGE_THIS_SECRET_KEY"

DATABASE = "webnora.db"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "webnora123"


# -------------------------
# DATABASE
# -------------------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():

    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            service TEXT,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# -------------------------
# HOME
# -------------------------

@app.route("/")
def home():
    return render_template("index.html")


# -------------------------
# CONTACT FORM
# -------------------------

@app.route("/contact", methods=["POST"])
def contact():

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    service = request.form.get("service", "").strip()
    message = request.form.get("message", "").strip()

    if not name or not email or not message:
        return "Please fill in all required fields.", 400

    conn = get_db()

    conn.execute("""
        INSERT INTO messages
        (name, email, phone, service, message, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        name,
        email,
        phone,
        service,
        message,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()

    return render_template("success.html")


# -------------------------
# ADMIN LOGIN REQUIRED
# -------------------------

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))

        return function(*args, **kwargs)

    return wrapper


# -------------------------
# ADMIN LOGIN
# -------------------------

@app.route("/admin", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:

            session["admin_logged_in"] = True

            return redirect(url_for("dashboard"))

        return render_template(
            "admin_login.html",
            error="Invalid username or password."
        )

    return render_template("admin_login.html")


# -------------------------
# ADMIN DASHBOARD
# -------------------------

@app.route("/dashboard")
@login_required
def dashboard():

    conn = get_db()

    messages = conn.execute("""
        SELECT * FROM messages
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "admin.html",
        messages=messages
    )


# -------------------------
# DELETE MESSAGE
# -------------------------

@app.route("/delete/<int:message_id>")
@login_required
def delete_message(message_id):

    conn = get_db()

    conn.execute(
        "DELETE FROM messages WHERE id = ?",
        (message_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


# -------------------------
# LOGOUT
# -------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("admin_login"))


# -------------------------
# START SERVER
# -------------------------

if __name__ == "__main__":

    init_db()

    print("")
    print("==============================")
    print("        WEBNORA SERVER")
    print("==============================")
    print("")
    print("Website:")
    print("http://127.0.0.1:5000")
    print("")
    print("Admin:")
    print("http://127.0.0.1:5000/admin")
    print("")
    print("==============================")

    app.run(
        debug=False,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )