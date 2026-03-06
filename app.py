from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector
import pandas as pd
from flask_bcrypt import Bcrypt
from model import train_model
import os

app = Flask(__name__)
app.secret_key = "enterprise_secret"
bcrypt = Bcrypt(app)

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="NOITIK_@_9304",
        database="inventory_db"
    )

# LANDING
@app.route("/")
def landing():
    return render_template("landing.html")

# REGISTER
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = bcrypt.generate_password_hash(request.form["password"]).decode("utf-8")
        role = request.form["role"]

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username,email,password,role) VALUES (%s,%s,%s,%s)",
            (username,email,password,role)
        )

        conn.commit()
        return redirect("/login")

    return render_template("register.html")

# LOGIN
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s",(username,))
        user = cursor.fetchone()

        if user and bcrypt.check_password_hash(user["password"], password):
            session["user"] = user["username"]
            session["role"] = user["role"]
            session["profile_pic"] = user["profile_pic"]
            return redirect("/dashboard")

        return "Invalid credentials"

    return render_template("login.html")

# DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    conn = get_db()
    df = pd.read_sql("SELECT * FROM sales_data", conn)

    months = df["month"].tolist() if not df.empty else []
    sales = df["sales"].tolist() if not df.empty else []

    return render_template("dashboard.html",
                           months=months,
                           sales=sales,
                           role=session["role"],
                           profile_pic=session.get("profile_pic"))

# PROFILE
@app.route("/profile", methods=["GET","POST"])
def profile():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        file = request.files["profile_pic"]
        filename = file.filename
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET profile_pic=%s WHERE username=%s",
                       (filename, session["user"]))
        conn.commit()

        session["profile_pic"] = filename

    return render_template("profile.html",
                           profile_pic=session.get("profile_pic"))

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
