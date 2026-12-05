import sqlite3

DATABASE = "students.db"

def create_database():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            roll_number TEXT UNIQUE NOT NULL,

            course TEXT NOT NULL,

            password TEXT NOT NULL

        )
    """)

    # Add Semester Column
    cursor.execute("PRAGMA table_info(students)")
    columns = [column[1] for column in cursor.fetchall()]

    if "semester" not in columns:
        cursor.execute("""
            ALTER TABLE students
            ADD COLUMN semester TEXT DEFAULT 'Not Set'
        """)

    # Create Marks Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS marks(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            student_id INTEGER NOT NULL,

            subject_name TEXT NOT NULL,

            max_marks INTEGER NOT NULL,

            obtained_marks INTEGER NOT NULL,

            FOREIGN KEY(student_id) REFERENCES students(id),

            UNIQUE(student_id, subject_name)

        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT UNIQUE NOT NULL,

            password TEXT NOT NULL

        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            student_id INTEGER NOT NULL,

            attendance_date TEXT NOT NULL,

            status TEXT NOT NULL,

            FOREIGN KEY(student_id) REFERENCES students(id)

        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO admins(username, password)
        VALUES('admin', 'admin123')
    """)

    conn.commit()
    conn.close()

    print("Database Created Successfully!")

def save_student(name, roll_number, course, password, semester):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students
        (name, roll_number, course, password, semester)
        VALUES (?, ?, ?, ?, ?)
    """, (
        name,
        roll_number,
        course,
        password,
        semester
    ))

    conn.commit()
    conn.close()

    print("Student Saved Successfully!")

def get_all_students():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students"
    )

    students = cursor.fetchall()

    conn.close()

    return students
def update_student(id, name, roll_number, course, semester):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE students
        SET name=?,
            roll_number=?,
            course=?,
            semester=?
        WHERE id=?
    """, (
        name,
        roll_number,
        course,
        semester,
        id
    ))

    conn.commit()
    conn.close()

    print("Student Updated Successfully!")

def delete_student(id):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    DELETE FROM students
    WHERE id=?
    """,
    (id,))

    conn.commit()
    conn.close()

    print("Student Deleted Successfully!")

def search_student(keyword):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM students

    WHERE name LIKE ?
    OR roll_number LIKE ?

    """,
    (
        "%" + keyword + "%",
        "%" + keyword + "%"
    ))

    students = cursor.fetchall()

    conn.close()

    return students

def check_student_login(roll_number, password):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM students
    WHERE roll_number=?
    AND password=?

    """,
    (
        roll_number,
        password
    ))

    student = cursor.fetchone()

    conn.close()

    return student

def get_student_by_id(id):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    )

    student = cursor.fetchone()
    print(student)
    conn.close()

    return student    

from datetime import date

def mark_attendance(student_id, status):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    today = date.today().strftime("%Y-%m-%d")

    cursor.execute("""
        INSERT INTO attendance (student_id, attendance_date, status)
        VALUES (?, ?, ?)
    """, (student_id, today, status))

    conn.commit()
    conn.close()

    print("Attendance Saved Successfully!")    

def get_attendance_by_student(student_id):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT attendance_date, status
        FROM attendance
        WHERE student_id=?
        ORDER BY attendance_date DESC
    """, (student_id,))

    attendance = cursor.fetchall()

    conn.close()
    return attendance
def total_students():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")

    total = cursor.fetchone()[0]

    conn.close()

    return total
from datetime import date

def present_today():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    today = date.today().strftime("%Y-%m-%d")

    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE attendance_date=?
        AND status='Present'
    """, (today,))

    total = cursor.fetchone()[0]

    conn.close()

    return total

def absent_today():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    today = date.today().strftime("%Y-%m-%d")

    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE attendance_date=?
        AND status='Absent'
    """, (today,))

    total = cursor.fetchone()[0]

    conn.close()

    return total  
def total_attendance_records():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM attendance")

    total = cursor.fetchone()[0]

    conn.close()

    return total             
def save_marks(student_id, subject_name, max_marks, obtained_marks):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO marks
        (student_id, subject_name, max_marks, obtained_marks)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(student_id, subject_name)
        DO UPDATE SET
            max_marks=excluded.max_marks,
            obtained_marks=excluded.obtained_marks
    """, (student_id, subject_name, max_marks, obtained_marks))

    conn.commit()
    conn.close()


def get_student_marks(student_id):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT subject_name, max_marks, obtained_marks
        FROM marks
        WHERE student_id=?
        ORDER BY subject_name
    """, (student_id,))

    records = cursor.fetchall()
    conn.close()

    return records