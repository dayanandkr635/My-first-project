
from flask import Flask, render_template, request, redirect, url_for, session
import json
import os
from datetime import date, timedelta
from functools import wraps

app = Flask(__name__)
app.secret_key = "attendance_manager_secret_key"

DATA_FILE = "attendance_data.json"

USERNAME = "admin"
PASSWORD = "admin123"


def load_data():
    if not os.path.exists(DATA_FILE):
        return {}

    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, FileNotFoundError):
        return {}


def save_data(data):
    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


@app.route("/", methods=["GET"])
def login():
    if "username" in session:
        return redirect(url_for("home"))
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def do_login():
    username = request.form.get("username")
    password = request.form.get("password")

    if username == USERNAME and password == PASSWORD:
        session["username"] = username
        return redirect(url_for("home"))

    return redirect(url_for("login"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def home():
    students = load_data()

    total_students = len(students)
    total_present = sum(s.get("present", 0) for s in students.values())
    total_classes = sum(s.get("total", 0) for s in students.values())

    average = (
        round((total_present / total_classes) * 100, 1)
        if total_classes > 0 else 0
    )

    return render_template(
        "index.html",
        students=students,
        total_students=total_students,
        average=average,
        total_classes=total_classes,
        today=date.today().isoformat()
    )


@app.route("/add-student", methods=["POST"])
@login_required
def add_student():
    students = load_data()

    roll = request.form.get("roll", "").strip()
    name = request.form.get("name", "").strip()

    if not roll or not name or roll in students:
        return redirect(url_for("home"))

    students[roll] = {
        "name": name,
        "present": 0,
        "total": 0,
        "records": {}
    }

    save_data(students)
    return redirect(url_for("home"))


@app.route("/attendance", methods=["POST"])
@login_required
def mark_attendance():
    students = load_data()

    roll = request.form.get("roll")
    status = request.form.get("status")
    attendance_date = request.form.get("attendance_date")

    if roll not in students:
        return redirect(url_for("home"))

    if status not in ["Present", "Absent"]:
        return redirect(url_for("home"))

    try:
        selected_date = date.fromisoformat(attendance_date)
    except (ValueError, TypeError):
        return redirect(url_for("home"))

    if selected_date > date.today():
        return redirect(url_for("home"))

    student = students[roll]
    student.setdefault("records", {})
    student.setdefault("present", 0)
    student.setdefault("total", 0)

    # Same date par dobara attendance add nahi hogi
    if attendance_date in student["records"]:
        return redirect(url_for("student_history", roll=roll))

    student["records"][attendance_date] = status
    student["total"] += 1

    if status == "Present":
        student["present"] += 1

    save_data(students)
    return redirect(url_for("home"))


@app.route("/history/<roll>")
@login_required
def student_history(roll):
    students = load_data()

    if roll not in students:
        return redirect(url_for("home"))

    student = students[roll]

    records = student.get("records", {})
    history = sorted(records.items(), reverse=True)

    today = date.today()
    yesterday = today - timedelta(days=1)

    return render_template(
        "history.html",
        roll=roll,
        student=student,
        history=history,
        today=today.isoformat(),
        yesterday=yesterday.isoformat()
    )


@app.route("/edit-attendance/<roll>/<attendance_date>", methods=["POST"])
@login_required
def edit_attendance(roll, attendance_date):
    students = load_data()

    if roll not in students:
        return redirect(url_for("home"))

    try:
        selected_date = date.fromisoformat(attendance_date)
    except (ValueError, TypeError):
        return redirect(url_for("student_history", roll=roll))

    today = date.today()
    yesterday = today - timedelta(days=1)

    # Sirf aaj aur kal ki attendance edit hogi
    if selected_date not in [today, yesterday]:
        return redirect(url_for("student_history", roll=roll))

    student = students[roll]
    records = student.get("records", {})

    if attendance_date not in records:
        return redirect(url_for("student_history", roll=roll))

    new_status = request.form.get("status")

    if new_status not in ["Present", "Absent"]:
        return redirect(url_for("student_history", roll=roll))

    old_status = records[attendance_date]

    if old_status != new_status:

        if old_status == "Present":
            student["present"] = max(0, student.get("present", 0) - 1)

        if new_status == "Present":
            student["present"] = student.get("present", 0) + 1

        # Sirf status update hoga, total classes nahi badhegi
        records[attendance_date] = new_status

        save_data(students)

    return redirect(url_for("student_history", roll=roll))


@app.route("/edit-student/<roll>", methods=["POST"])
@login_required
def edit_student(roll):
    students = load_data()

    if roll not in students:
        return redirect(url_for("home"))

    name = request.form.get("name", "").strip()

    if name:
        students[roll]["name"] = name
        save_data(students)

    return redirect(url_for("home"))


@app.route("/delete-student/<roll>", methods=["POST"])
@login_required
def delete_student(roll):
    students = load_data()

    if roll in students:
        del students[roll]
        save_data(students)

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
