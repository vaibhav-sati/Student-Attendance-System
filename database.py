import sqlite3

DB_NAME = "attendance.db"


def get_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll TEXT NOT NULL UNIQUE,
                course TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll TEXT NOT NULL,
                attendance_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
                UNIQUE(roll, attendance_date),
                FOREIGN KEY (roll) REFERENCES students(roll) ON DELETE CASCADE
            )
        """)


def add_student(name, roll, course):
    try:
        with get_connection() as connection:
            connection.execute(
                "INSERT INTO students (name, roll, course) VALUES (?, ?, ?)",
                (name, roll, course)
            )
        return True, "Student added successfully."
    except sqlite3.IntegrityError:
        return False, "That roll number already exists. Use a unique roll number."


def get_students():
    with get_connection() as connection:
        return connection.execute(
            "SELECT id, name, roll, course FROM students ORDER BY name"
        ).fetchall()


def delete_student(roll):
    with get_connection() as connection:
        connection.execute("DELETE FROM students WHERE roll = ?", (roll,))


def save_attendance(roll, attendance_date, status):
    try:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO attendance (roll, attendance_date, status)
                VALUES (?, ?, ?)
                ON CONFLICT(roll, attendance_date)
                DO UPDATE SET status = excluded.status
                """,
                (roll, attendance_date, status)
            )
        return True, "Attendance saved successfully."
    except sqlite3.IntegrityError:
        return False, "Could not save attendance. Check the student record."


def get_attendance():
    with get_connection() as connection:
        return connection.execute(
            """
            SELECT id, roll, attendance_date, status
            FROM attendance
            ORDER BY attendance_date DESC, roll
            """
        ).fetchall()


def get_attendance_for_date(attendance_date):
    with get_connection() as connection:
        return connection.execute(
            """
            SELECT id, roll, attendance_date, status
            FROM attendance
            WHERE attendance_date = ?
            ORDER BY roll
            """,
            (attendance_date,)
        ).fetchall()


def get_report():
    with get_connection() as connection:
        return connection.execute(
            """
            SELECT
                s.name,
                s.roll,
                s.course,
                COUNT(a.id) AS total_classes,
                COALESCE(SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END), 0) AS present,
                COALESCE(SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END), 0) AS absent,
                CASE
                    WHEN COUNT(a.id) = 0 THEN 0
                    ELSE ROUND(
                        100.0 * SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) / COUNT(a.id),
                        2
                    )
                END AS attendance_percentage
            FROM students s
            LEFT JOIN attendance a ON s.roll = a.roll
            GROUP BY s.id, s.name, s.roll, s.course
            ORDER BY s.name
            """
        ).fetchall()
