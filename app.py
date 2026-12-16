
from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)
import pandas as pd
import os
import sqlite3

from werkzeug.utils import secure_filename
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import create_database, DATABASE

app = Flask(__name__)

# Development secret. Replace with an environment secret before deployment.
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "trendscope-development-secret-change-before-deployment"
)

UPLOAD_FOLDER = "dataset"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Create the user database
create_database()


def get_database():
    return sqlite3.connect(DATABASE)


@app.route("/")
def home():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not name or not email or not password:
        flash("Please fill in all registration fields.", "error")
        return redirect(url_for("home"))

    if len(password) < 8:
        flash("Password must contain at least 8 characters.", "error")
        return redirect(url_for("home"))

    try:
        connection = get_database()

        connection.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, generate_password_hash(password))
        )

        connection.commit()
        connection.close()

        flash("Account created! Please sign in.", "success")

    except sqlite3.IntegrityError:
        flash("This email is already registered.", "error")

    return redirect(url_for("home"))


@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    connection = get_database()
    user = connection.execute(
        "SELECT id, name, email, password FROM users WHERE email = ?",
        (email,)
    ).fetchone()
    connection.close()

    if user and check_password_hash(user[3], password):
        session.clear()
        session["user_id"] = user[0]
        session["user_name"] = user[1]

        if request.form.get("remember"):
            session.permanent = True

        return redirect(url_for("dashboard"))

    flash("Incorrect email or password.", "error")
    return redirect(url_for("home"))


@app.route("/dashboard")
def dashboard():
    if not session.get("user_id"):
        return redirect(url_for("home"))

    return render_template(
        "dashboard.html",
        user_name=session.get("user_name")
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/upload", methods=["POST"])
def upload():
    if not session.get("user_id"):
        return redirect(url_for("home"))

    file = request.files.get("file")

    if not file or file.filename == "":
        return render_template(
            "dashboard.html",
            error="Please select a CSV file."
        )

    if not file.filename.lower().endswith(".csv"):
        return render_template(
            "dashboard.html",
            error="Only CSV files are supported."
        )

    try:
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        df = pd.read_csv(filepath)

        # Find the column containing social media text
        text_columns = {
            col.lower(): col for col in df.columns
        }

        text_column = next(
            (text_columns[col] for col in ["text", "post", "content"]
             if col in text_columns),
            None
        )

        if text_column is None:
            return render_template(
                "dashboard.html",
                error="CSV must contain a text, post or content column."
            )

        total_posts = len(df)

        if "likes" in df.columns:
            likes = pd.to_numeric(
                df["likes"], errors="coerce"
            ).fillna(0)
            average_likes = round(likes.mean(), 2)
        else:
            average_likes = 0

        return render_template(
            "dashboard.html",
            user_name=session.get("user_name"),
            total_posts=total_posts,
            average_likes=average_likes,
            filename=filename,
            success="Dataset uploaded and analyzed successfully!"
        )

    except Exception as e:
        return render_template(
            "dashboard.html",
            user_name=session.get("user_name"),
            error=f"Unable to analyze this file: {e}"
        )


if __name__ == "__main__":
    app.run(debug=True)
