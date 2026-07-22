from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'quantai_secret_key_123'

# Helper function to get database connection with Foreign Keys enabled
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row  # Returns rows as dictionary-like objects
    return conn

def calculate_next_reset(interval_str):
    """Calculates next reset timestamp based on interval string like '3h', '24h', '5h'"""
    now = datetime.now()
    hours = 24
    if interval_str and interval_str.endswith('h'):
        try:
            hours = int(interval_str[:-1])
        except ValueError:
            hours = 24
    next_time = now + timedelta(hours=hours)
    return next_time.strftime('%Y-%m-%d %H:%M:%S')

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Create Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    
    # 2. Create Platforms Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS platforms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            platform_name TEXT NOT NULL,
            plan TEXT NOT NULL,
            max_limit INTEGER NOT NULL,
            used_messages INTEGER DEFAULT 0,
            reset_interval TEXT NOT NULL,
            last_reset TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            next_reset TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # 3. Create History Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            platform TEXT NOT NULL,
            action TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Initialize the database on startup
init_db()

@app.route("/")
def home():
    if "user_id" in session:
        return redirect("/dashboard")
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        conn = get_db_connection()
        cursor = conn.cursor()
        user = cursor.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash("Welcome back!", "success")
            return redirect("/dashboard")
        else:
            flash("Invalid email or password.", "error")
            return redirect("/login")

    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_password)
            )
            conn.commit()

            user_id = cursor.lastrowid
            default_platforms = [
                (user_id, 'ChatGPT', 'Plus', 40, 0, '3h', None),
                (user_id, 'Claude', 'Pro', 45, 0, '5h', None),
                (user_id, 'Gemini', 'Advanced', 100, 0, '24h', None),
                (user_id, 'Copilot', 'Free', 30, 0, '24h', None)
            ]
            cursor.executemany(
                '''INSERT INTO platforms (user_id, platform_name, plan, max_limit, used_messages, reset_interval, next_reset) 
                   VALUES (?, ?, ?, ?, ?, ?, ?)''',
                default_platforms
            )
            conn.commit()
            conn.close()

            flash("Account created successfully! Please log in.", "success")
            return redirect("/login")

        except sqlite3.IntegrityError:
            conn.close()
            flash("An account with that email already exists.", "error")
            return redirect("/signup")

    return render_template("signup.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()

    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute(
        '''UPDATE platforms 
           SET used_messages = 0, last_reset = CURRENT_TIMESTAMP, next_reset = NULL 
           WHERE user_id = ? AND next_reset IS NOT NULL AND next_reset <= ?''',
        (session["user_id"], now_str)
    )
    conn.commit()

    platforms = cursor.execute(
        "SELECT * FROM platforms WHERE user_id = ?", 
        (session["user_id"],)
    ).fetchall()
    conn.close()

    return render_template("dashboard.html", platforms=platforms)

@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()
    history_items = cursor.execute(
        "SELECT * FROM history WHERE user_id = ? ORDER BY timestamp DESC",
        (session["user_id"],)
    ).fetchall()
    conn.close()

    return render_template("history.html", history_items=history_items)

@app.route("/analytics")
def analytics():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("analytics.html")

@app.route("/settings", methods=["GET", "POST"])
def settings():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        platform_id = request.form.get("platform_id")
        plan = request.form.get("plan")
        max_limit = int(request.form.get("max_limit"))
        reset_interval = request.form.get("reset_interval")

        cursor.execute(
            '''UPDATE platforms 
               SET plan = ?, max_limit = ?, reset_interval = ? 
               WHERE id = ? AND user_id = ?''',
            (plan, max_limit, reset_interval, platform_id, session["user_id"])
        )
        conn.commit()
        flash("Settings saved successfully!", "success")

    platforms = cursor.execute(
        "SELECT * FROM platforms WHERE user_id = ?", 
        (session["user_id"],)
    ).fetchall()
    conn.close()

    return render_template("settings.html", platforms=platforms)

@app.route("/settings/add", methods=["POST"])
def add_platform():
    if "user_id" not in session:
        return redirect("/login")

    platform_name = request.form.get("platform_name")
    plan = request.form.get("plan")
    max_limit = int(request.form.get("max_limit"))
    reset_interval = request.form.get("reset_interval")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        '''INSERT INTO platforms (user_id, platform_name, plan, max_limit, used_messages, reset_interval, next_reset) 
           VALUES (?, ?, ?, ?, 0, ?, NULL)''',
        (session["user_id"], platform_name, plan, max_limit, reset_interval)
    )
    conn.commit()
    conn.close()

    flash(f"Added custom tracker for {platform_name}!", "success")
    return redirect("/settings")

@app.route("/settings/delete", methods=["POST"])
def delete_platform():
    if "user_id" not in session:
        return redirect("/login")

    platform_id = request.form.get("platform_id")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM platforms WHERE id = ? AND user_id = ?",
        (platform_id, session["user_id"])
    )
    conn.commit()
    conn.close()

    flash("Tracker removed successfully.", "info")
    return redirect("/settings")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect("/login")

# --- API Endpoints ---

@app.route("/api/analytics")
def get_analytics():
    if "user_id" not in session:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401

    conn = get_db_connection()
    cursor = conn.cursor()
    platforms = cursor.execute(
        "SELECT platform_name, used_messages FROM platforms WHERE user_id = ?",
        (session["user_id"],)
    ).fetchall()
    conn.close()

    labels = [p["platform_name"] for p in platforms]
    data = [p["used_messages"] for p in platforms]

    return jsonify({
        "status": "success",
        "labels": labels,
        "data": data
    })

@app.route("/api/usage", methods=["POST"])
def update_usage():
    if "user_id" not in session:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401

    data = request.get_json()
    platform_id = data.get("platform_id")
    change = data.get("change", 1)

    conn = get_db_connection()
    cursor = conn.cursor()

    platform = cursor.execute(
        "SELECT * FROM platforms WHERE id = ? AND user_id = ?",
        (platform_id, session["user_id"])
    ).fetchone()

    if not platform:
        conn.close()
        return jsonify({"status": "error", "message": "Platform not found"}), 404

    new_used = max(0, min(platform["max_limit"], platform["used_messages"] + change))
    
    next_reset = platform["next_reset"]
    if new_used > 0:
        if not next_reset:
            next_reset = calculate_next_reset(platform["reset_interval"])
    else:
        next_reset = None

    cursor.execute(
        "UPDATE platforms SET used_messages = ?, next_reset = ? WHERE id = ?",
        (new_used, next_reset, platform_id)
    )

    action_text = f"+{change} Prompt" if change > 0 else f"{change} Prompt"
    cursor.execute(
        "INSERT INTO history (user_id, platform, action) VALUES (?, ?, ?)",
        (session["user_id"], platform["platform_name"], action_text)
    )

    conn.commit()
    conn.close()

    return jsonify({"status": "success", "new_used": new_used})

@app.route("/api/reset", methods=["POST"])
def reset_usage():
    if "user_id" not in session:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401

    data = request.get_json()
    platform_id = data.get("platform_id")

    conn = get_db_connection()
    cursor = conn.cursor()

    platform = cursor.execute(
        "SELECT * FROM platforms WHERE id = ? AND user_id = ?",
        (platform_id, session["user_id"])
    ).fetchone()

    if not platform:
        conn.close()
        return jsonify({"status": "error", "message": "Platform not found"}), 404

    cursor.execute(
        "UPDATE platforms SET used_messages = 0, last_reset = CURRENT_TIMESTAMP, next_reset = NULL WHERE id = ?",
        (platform_id,)
    )

    cursor.execute(
        "INSERT INTO history (user_id, platform, action) VALUES (?, ?, ?)",
        (session["user_id"], platform["platform_name"], "Reset Counter")
    )

    conn.commit()
    conn.close()

    return jsonify({"status": "success"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
