"""
mock_data/init_db.py
Initializes the SQLite school ERP database with schema and realistic seed data.
After populating, automatically exports all tables to JSON files in mock_data/
to satisfy the project structure requirement.

Run:  python mock_data/init_db.py
"""
import sqlite3
import json
import os
import random
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "school_erp.db"
JSON_DIR = Path(__file__).resolve().parent

STUDENTS = [
    {"id": "STU101", "name": "Anupam Hegde",   "grade": "10"},
    {"id": "STU102", "name": "Priya Sharma",    "grade": "10"},
    {"id": "STU103", "name": "Rohan Mehta",     "grade": "9"},
    {"id": "STU104", "name": "Sneha Iyer",      "grade": "10"},
    {"id": "STU105", "name": "Arjun Nair",      "grade": "9"},
    {"id": "STU106", "name": "Kavya Reddy",     "grade": "10"},
    {"id": "STU107", "name": "Vikram Patil",    "grade": "11"},
    {"id": "STU108", "name": "Divya Menon",     "grade": "11"},
    {"id": "STU109", "name": "Rahul Desai",     "grade": "9"},
    {"id": "STU110", "name": "Neha Kulkarni",   "grade": "10"},
]

SUBJECTS = [
    "Mathematics", "Physics", "Chemistry", "Biology",
    "English", "History", "Geography", "Computer Science",
]
MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

random.seed(42)


# ── Schema ───────────────────────────────────────────────────────────────────

def create_tables(conn: sqlite3.Connection) -> None:
    conn.executescript("""
        DROP TABLE IF EXISTS students;
        DROP TABLE IF EXISTS attendance;
        DROP TABLE IF EXISTS marks;
        DROP TABLE IF EXISTS fees;
        DROP TABLE IF EXISTS homework;
        DROP TABLE IF EXISTS timetable;
        DROP TABLE IF EXISTS chat_history;

        CREATE TABLE students (
            id    TEXT PRIMARY KEY,
            name  TEXT NOT NULL,
            grade TEXT NOT NULL
        );

        CREATE TABLE attendance (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            date       TEXT NOT NULL,
            status     TEXT NOT NULL CHECK(status IN ('Present','Absent')),
            subject    TEXT NOT NULL
        );

        CREATE TABLE marks (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id     TEXT    NOT NULL,
            subject        TEXT    NOT NULL,
            marks_obtained INTEGER NOT NULL,
            max_marks      INTEGER NOT NULL,
            semester       TEXT    NOT NULL
        );

        CREATE TABLE fees (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id   TEXT    NOT NULL,
            month        TEXT    NOT NULL,
            amount       REAL    NOT NULL,
            status       TEXT    NOT NULL CHECK(status IN ('Paid','Pending')),
            payment_date TEXT
        );

        CREATE TABLE homework (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id       TEXT NOT NULL,
            subject          TEXT NOT NULL,
            assignment_title TEXT NOT NULL,
            due_date         TEXT NOT NULL,
            status           TEXT NOT NULL CHECK(status IN ('Completed','Pending'))
        );

        CREATE TABLE timetable (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            grade       TEXT NOT NULL,
            day_of_week TEXT NOT NULL,
            class_time  TEXT NOT NULL,
            subject     TEXT NOT NULL,
            room        TEXT NOT NULL
        );

        CREATE TABLE chat_history (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            message    TEXT NOT NULL,
            intent     TEXT NOT NULL,
            response   TEXT NOT NULL,
            status     TEXT NOT NULL,
            plan       TEXT NOT NULL DEFAULT '[]',
            created_at TEXT NOT NULL
        );
    """)
    conn.commit()


# ── Seed helpers ─────────────────────────────────────────────────────────────

def seed_students(conn: sqlite3.Connection) -> None:
    conn.executemany(
        "INSERT INTO students (id, name, grade) VALUES (:id, :name, :grade)",
        STUDENTS,
    )
    conn.commit()


def seed_attendance(conn: sqlite3.Connection) -> list[dict]:
    base_date = datetime(2025, 1, 1)
    records = []
    for student in STUDENTS:
        for i in range(20):
            date = (base_date + timedelta(days=i * 2)).strftime("%Y-%m-%d")
            if student["id"] == "STU101":
                status = "Absent" if random.random() < 0.1 else "Present"
            else:
                status = random.choice(["Present", "Absent"])
            subject = random.choice(SUBJECTS)
            records.append({"student_id": student["id"], "date": date, "status": status, "subject": subject})
    conn.executemany(
        "INSERT INTO attendance (student_id, date, status, subject) VALUES (:student_id, :date, :status, :subject)",
        records,
    )
    conn.commit()
    return records


def seed_marks(conn: sqlite3.Connection) -> list[dict]:
    records = []
    semesters = ["Semester 1", "Semester 2"]
    for student in STUDENTS:
        for subject in SUBJECTS:
            for sem in semesters:
                max_marks = random.randint(50, 100)
                if student["id"] == "STU101":
                    marks = random.randint(max_marks - 10, max_marks)
                else:
                    marks = random.randint(max_marks // 2, max_marks)
                records.append({
                    "student_id": student["id"],
                    "subject": subject,
                    "marks_obtained": marks,
                    "max_marks": max_marks,
                    "semester": sem,
                })
    conn.executemany(
        "INSERT INTO marks (student_id, subject, marks_obtained, max_marks, semester) "
        "VALUES (:student_id, :subject, :marks_obtained, :max_marks, :semester)",
        records,
    )
    conn.commit()
    return records


def seed_fees(conn: sqlite3.Connection) -> list[dict]:
    records = []
    for student in STUDENTS:
        for idx, month in enumerate(MONTHS):
            status = random.choice(["Paid", "Pending"])
            payment_date = None
            if status == "Paid":
                payment_date = (datetime(2025, 1, 1) + timedelta(days=idx * 30 + random.randint(0, 28))).strftime("%Y-%m-%d")
            records.append({
                "student_id": student["id"],
                "month": month,
                "amount": 1500.0,
                "status": status,
                "payment_date": payment_date,
            })
    conn.executemany(
        "INSERT INTO fees (student_id, month, amount, status, payment_date) "
        "VALUES (:student_id, :month, :amount, :status, :payment_date)",
        records,
    )
    conn.commit()
    return records


def seed_homework(conn: sqlite3.Connection) -> list[dict]:
    assignments = [
        "Algebra Problem Set", "Physics Lab Report", "Chemistry Equations",
        "Biology Diagram Drawing", "Essay on Shakespeare", "World War II Analysis",
        "Map Plotting Exercise", "Python Programming Task", "Geometry Theorems Proof",
        "Electromagnetism Quiz",
    ]
    base_date = datetime(2025, 6, 1)
    records = []
    for student in STUDENTS:
        for i in range(20):
            subject = random.choice(SUBJECTS)
            assignment_title = random.choice(assignments) + f" - {subject}"
            due_date = (base_date + timedelta(days=i * 3)).strftime("%Y-%m-%d")
            if student["id"] == "STU101" and random.random() > 0.2:
                status = "Completed"
            else:
                status = random.choice(["Completed", "Pending"])
            records.append({
                "student_id": student["id"],
                "subject": subject,
                "assignment_title": assignment_title,
                "due_date": due_date,
                "status": status,
            })
    conn.executemany(
        "INSERT INTO homework (student_id, subject, assignment_title, due_date, status) "
        "VALUES (:student_id, :subject, :assignment_title, :due_date, :status)",
        records,
    )
    conn.commit()
    return records


def seed_timetable(conn: sqlite3.Connection) -> list[dict]:
    grades = ["9", "10", "11"]
    time_slots = ["08:00-09:00", "09:00-10:00", "10:30-11:30", "11:30-12:30", "13:00-14:00", "14:00-15:00"]
    rooms = ["Room 101", "Room 102", "Room 103", "Lab A", "Lab B", "Hall C"]
    records = []
    for grade in grades:
        for day in DAYS:
            for slot in time_slots:
                parity = (DAYS.index(day) + time_slots.index(slot)) % len(SUBJECTS)
                subject = SUBJECTS[parity]
                room = random.choice(rooms)
                records.append({"grade": grade, "day_of_week": day, "class_time": slot, "subject": subject, "room": room})
    conn.executemany(
        "INSERT INTO timetable (grade, day_of_week, class_time, subject, room) "
        "VALUES (:grade, :day_of_week, :class_time, :subject, :room)",
        records,
    )
    conn.commit()
    return records


# ── JSON export ───────────────────────────────────────────────────────────────

def export_json(conn: sqlite3.Connection) -> None:
    """Export all ERP tables to JSON files alongside the database."""
    conn.row_factory = sqlite3.Row
    tables = {
        "attendance.json": "SELECT * FROM attendance ORDER BY student_id, date",
        "marks.json":      "SELECT * FROM marks ORDER BY student_id, subject, semester",
        "fees.json":       "SELECT * FROM fees ORDER BY student_id, id",
        "homework.json":   "SELECT * FROM homework ORDER BY student_id, due_date",
        "timetable.json":  "SELECT * FROM timetable ORDER BY grade, day_of_week, class_time",
        "students.json":   "SELECT * FROM students ORDER BY id",
    }
    cursor = conn.cursor()
    for filename, query in tables.items():
        cursor.execute(query)
        rows = [dict(r) for r in cursor.fetchall()]
        out_path = JSON_DIR / filename
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=2, default=str)
        print(f"  Exported {len(rows):>4} rows -> {out_path.name}")


# ── Main ──────────────────────────────────────────────────────────────────────

def init_db() -> None:
    if DB_PATH.exists():
        os.remove(DB_PATH)
        print(f"Removed existing database: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    try:
        print("Creating tables...")
        create_tables(conn)

        print("Seeding data...")
        seed_students(conn)
        att  = seed_attendance(conn);  print(f"  attendance : {len(att)} rows")
        mks  = seed_marks(conn);       print(f"  marks      : {len(mks)} rows")
        fees = seed_fees(conn);        print(f"  fees       : {len(fees)} rows")
        hw   = seed_homework(conn);    print(f"  homework   : {len(hw)} rows")
        tt   = seed_timetable(conn);   print(f"  timetable  : {len(tt)} rows")

        print("\nExporting JSON mock data files...")
        export_json(conn)

        print(f"\n[OK] Database initialized: {DB_PATH}")
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
