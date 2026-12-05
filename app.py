from flask import Flask, render_template, request, redirect, url_for, session, flash
import re

from database import (
    create_database,
    save_student,
    get_all_students,
    delete_student as delete_student_db,
    update_student,
    get_student_by_id,
    check_student_login,
    mark_attendance,
    get_attendance_by_student,
    total_students,
    present_today,
    absent_today,
    total_attendance_records,
    save_marks,
    get_student_marks
)


app = Flask(__name__)
app.secret_key = "student_management_secret_key"

# Create Database
create_database()


# Student Validation
def validate_student(name, roll_number, course, semester, student_id=None):

    name = name.strip()
    roll_number = roll_number.strip()
    course = course.strip()

    if not re.fullmatch(r"(?=.*[A-Za-z])[A-Za-z ]{3,}", name):
        return "Name must contain only letters and spaces."

    if not re.fullmatch(r"[A-Za-z0-9-]{3,}", roll_number):
        return "Roll Number must contain letters, numbers and hyphens."

    if not re.fullmatch(r"(?=.*[A-Za-z])[A-Za-z ]{3,}", course):
        return "Course must contain only letters and spaces."

    valid_semesters = [
        "1st Semester",
        "2nd Semester",
        "3rd Semester",
        "4th Semester",
        "5th Semester",
        "6th Semester",
        "7th Semester",
        "8th Semester"
    ]

    if semester not in valid_semesters:
        return "Please select a valid semester."

    # Check Duplicate Roll Number
    for student in get_all_students():

        if student[2].strip().lower() == roll_number.lower():

            if student_id is None or student[0] != student_id:
                return "This Roll Number already exists."

    return None


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# About Page
@app.route("/about")
def about():
    return render_template("about.html")


# Contact Page
@app.route("/contact")
def contact():
    return render_template("contact.html")


# Admin Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":

            session["admin"] = username

            return redirect(url_for("admin_dashboard"))

        else:

            flash("Invalid Admin Login", "error")
            return redirect(url_for("login"))

    return render_template("login.html")


# Admin Dashboard
@app.route("/admin-dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect(url_for("login"))

    students = get_all_students()

    courses = set(
        student[3].strip().lower()
        for student in students
        if student[3]
    )

    return render_template(
        "admin_dashboard.html",
        total_students=total_students(),
        total_teachers="Not Available",
        total_courses=len(courses),
        present_today=present_today(),
        absent_today=absent_today(),
        total_attendance=total_attendance_records()
    )


# Student Login
@app.route("/student-login", methods=["GET", "POST"])
def student_login():

    if request.method == "POST":

        roll_number = request.form["roll_number"]
        password = request.form["password"]

        student = check_student_login(roll_number, password)

        if student:

            session["student_id"] = student[0]

            return redirect(
                url_for("student_dashboard", id=student[0])
            )

        else:

            flash("Invalid Student Login", "error")
            return redirect(url_for("student_login"))

    return render_template("student_login.html")


# Add Student
@app.route("/add-student", methods=["GET", "POST"])
def add_student():

    if "admin" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        student_name = request.form.get("student_name", "").strip()
        roll_number = request.form.get("roll_number", "").strip()
        course = request.form.get("course", "").strip()
        password = request.form.get("password", "")
        semester = request.form.get("semester", "")

        error = validate_student(
            student_name,
            roll_number,
            course,
            semester
        )

        if error:

            flash(error, "error")
            return redirect(url_for("add_student"))

        if not password.strip():

            flash("Password cannot be empty.", "error")
            return redirect(url_for("add_student"))

        save_student(
            student_name,
            roll_number,
            course,
            password,
            semester
        )

        flash("Student added successfully!", "success")

        return redirect(url_for("students"))

    return render_template("add_student.html")


# View All Students
@app.route("/students")
def students():

    if "admin" not in session:
        return redirect(url_for("login"))

    student_list = get_all_students()

    return render_template(
        "students.html",
        students=student_list,
        total=len(student_list)
    )


# Search Student
@app.route("/search")
def search():

    if "admin" not in session:
        return redirect(url_for("login"))

    query = request.args.get("query", "").strip().lower()

    student_list = get_all_students()

    if query:

        student_list = [
            student for student in student_list
            if query in student[1].lower()
            or query in student[2].lower()
        ]

    return render_template(
        "students.html",
        students=student_list,
        total=len(student_list)
    )


# Edit Student
@app.route("/edit-student/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    if "admin" not in session:
        return redirect(url_for("login"))

    student = get_student_by_id(id)

    if not student:
        flash("Student not found!", "error")
        return redirect(url_for("students"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        roll_number = request.form.get("roll_number", "").strip()
        course = request.form.get("course", "").strip()
        semester = request.form.get("semester", "")

        error = validate_student(
            name,
            roll_number,
            course,
            semester,
            id
        )

        if error:

            flash(error, "error")
            return redirect(url_for("edit_student", id=id))

        update_student(
            id,
            name,
            roll_number,
            course,
            semester
        )

        flash("Student updated successfully!", "success")

        return redirect(url_for("students"))

    return render_template(
        "edit_student.html",
        student=student
    )


# Delete Student
@app.route("/delete/<int:id>")
def delete(id):

    if "admin" not in session:
        return redirect(url_for("login"))

    delete_student_db(id)

    flash("Student deleted successfully!", "success")

    return redirect(url_for("students"))


# Student Dashboard
@app.route("/student-dashboard/<int:id>")
def student_dashboard(id):

    if "student_id" not in session:
        return redirect(url_for("student_login"))

    if session["student_id"] != id:
        return redirect(url_for("student_login"))

    student = get_student_by_id(id)

    if not student:
        return redirect(url_for("student_login"))

    attendance = get_attendance_by_student(id)

    marks = get_student_marks(id)

    total_marks = sum(record[1] for record in marks)
    obtained_marks = sum(record[2] for record in marks)

    if total_marks > 0:

        percentage = round(
            (obtained_marks / total_marks) * 100,
            2
        )

    else:

        percentage = 0

    return render_template(
        "student_dashboard.html",
        student=student,
        attendance=attendance,
        marks=marks,
        percentage=percentage
    )


# Attendance
@app.route("/attendance", methods=["GET", "POST"])
def attendance():

    if "admin" not in session:
        return redirect(url_for("login"))

    student_list = get_all_students()

    if request.method == "POST":

        student_id = request.form["student_id"]
        status = request.form["status"]

        mark_attendance(student_id, status)

        flash("Attendance saved successfully!", "success")

        return redirect(url_for("attendance"))

    return render_template(
        "attendance.html",
        students=student_list
    )


# Attendance Report
@app.route("/attendance-report")
def attendance_report():

    if "admin" not in session:
        return redirect(url_for("login"))

    total = total_students()
    present = present_today()
    absent = absent_today()
    attendance = total_attendance_records()

    if total > 0:

        present_percent = round(
            (present / total) * 100,
            2
        )

        absent_percent = round(
            (absent / total) * 100,
            2
        )

    else:

        present_percent = 0
        absent_percent = 0

    return render_template(
        "attendance_report.html",
        total=total,
        present=present,
        absent=absent,
        attendance=attendance,
        present_percent=present_percent,
        absent_percent=absent_percent
    )


# Admin Marks
@app.route("/admin-marks", methods=["GET", "POST"])
def admin_marks():

    if "admin" not in session:
        return redirect(url_for("login"))

    student_list = get_all_students()

    if request.method == "POST":

        try:

            student_id = int(request.form["student_id"])
            subject_name = request.form["subject_name"].strip()
            max_marks = int(request.form["max_marks"])
            obtained_marks = int(request.form["obtained_marks"])

        except (ValueError, KeyError):

            flash("Please enter valid marks details!", "error")
            return redirect(url_for("admin_marks"))

        if (
            not subject_name
            or max_marks <= 0
            or obtained_marks < 0
            or obtained_marks > max_marks
        ):

            flash("Please enter valid marks!", "error")
            return redirect(url_for("admin_marks"))

        if not any(student[0] == student_id for student in student_list):

            flash("Please select a valid student!", "error")
            return redirect(url_for("admin_marks"))

        save_marks(
            student_id,
            subject_name,
            max_marks,
            obtained_marks
        )

        flash("Student marks saved successfully!", "success")

        return redirect(url_for("admin_marks"))

    return render_template(
        "admin_marks.html",
        students=student_list
    )


# Student Logout
@app.route("/student-logout")
def student_logout():

    session.pop("student_id", None)

    flash("You have been logged out successfully!", "success")

    return redirect(url_for("student_login"))


# Admin Logout
@app.route("/admin-logout")
def admin_logout():

    session.pop("admin", None)

    flash("Admin logged out successfully!", "success")

    return redirect(url_for("login"))


# Run Application
if __name__ == "__main__":
    app.run(debug=True)
