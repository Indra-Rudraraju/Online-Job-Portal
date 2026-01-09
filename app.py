from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "jobportal_secret_key"

# ---------------- DATABASE ----------------
def get_db():
    return sqlite3.connect("database.db")

def create_tables():
    db = get_db()
    cur = db.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        company TEXT,
        description TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id INTEGER,
        username TEXT
    )
    """)

    db.commit()
    db.close()

create_tables()

# ---------------- ROUTES ----------------

@app.route("/")
def home():
    return redirect("/login")

# ---------- USER REGISTER ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        db.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )
        db.commit()
        db.close()

        return redirect("/login")

    return render_template("register.html")

# ---------- USER LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        db.close()

        if user:
            session["user"] = username
            return redirect("/jobs")

    return render_template("login.html")

# ---------- JOB LIST ----------
@app.route("/jobs")
def jobs():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    jobs = db.execute("SELECT * FROM jobs").fetchall()
    db.close()

    return render_template("jobs.html", jobs=jobs)

# ---------- APPLY JOB ----------
@app.route("/apply/<int:job_id>")
def apply(job_id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    db.execute(
        "INSERT INTO applications (job_id, username) VALUES (?, ?)",
        (job_id, session["user"])
    )
    db.commit()
    db.close()

    return render_template("applied.html")

# ---------- ADMIN LOGIN ----------
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # fixed admin credentials
        if username == "admin" and password == "admin123":
            session["admin"] = True
            return redirect("/admin")

    return render_template("admin_login.html")

# ---------- ADMIN PANEL ----------
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if "admin" not in session:
        return redirect("/admin-login")

    if request.method == "POST":
        title = request.form["title"]
        company = request.form["company"]
        description = request.form["description"]

        db = get_db()
        db.execute(
            "INSERT INTO jobs (title, company, description) VALUES (?, ?, ?)",
            (title, company, description)
        )
        db.commit()
        db.close()

    return render_template("admin.html")

# ---------- ADMIN: VIEW APPLIED CANDIDATES ----------
@app.route("/admin-applications")
def admin_applications():
    if "admin" not in session:
        return redirect("/admin-login")

    db = get_db()
    applications = db.execute("""
        SELECT jobs.title, applications.username
        FROM applications
        JOIN jobs ON applications.job_id = jobs.id
    """).fetchall()
    db.close()

    return render_template("admin_applications.html", applications=applications)

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)

