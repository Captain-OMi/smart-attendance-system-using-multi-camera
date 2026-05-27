"""
Automatic student database loader.

👉 Purpose:
- Automatically inserts student records into students.db
- Updates existing student data if already present
- Avoids manually adding students one by one
"""

import sqlite3               # SQLite database handling
from pathlib import Path     # File path handling


# 📁 Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 📁 Student database file path
STUDENTS_DB = PROJECT_ROOT / "students.db"


# ========================= DATABASE CONNECTION =========================

def connect_db():
    """
    👉 Creates SQLite database connection
    """
    return sqlite3.connect(STUDENTS_DB)


# ========================= NORMALIZATION FUNCTIONS =========================

def normalize_student_id(value):
    """
    👉 Cleans student ID
    """
    return str(value).strip()


def normalize_roll_no(value):
    """
    👉 Cleans and converts roll number to uppercase
    """
    return str(value).strip().upper()


def normalize_name(value):
    """
    👉 Cleans and formats student name
    Example:
    "om rajesh aher" → "Om Rajesh Aher"
    """
    return " ".join(str(value).strip().title().split())


def normalize_course(value):
    """
    👉 Cleans and formats course name
    """
    return " ".join(str(value).strip().title().split())


def normalize_class_id(value):
    """
    👉 Cleans and converts class ID to uppercase
    """
    return str(value).strip().upper()


# ========================= TABLE STRUCTURE =========================

def ensure_class_id_column(cursor):
    """
    👉 Checks whether class_id column exists
    """

    # Get table column information
    cursor.execute("PRAGMA table_info(students)")

    columns = [row[1] for row in cursor.fetchall()]

    # Add class_id column if missing
    if "class_id" not in columns:
        cursor.execute(
            "ALTER TABLE students ADD COLUMN class_id TEXT"
        )


def create_table():
    """
    👉 Creates students table if not exists
    """

    conn = connect_db()
    cursor = conn.cursor()

    # Create students table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        stud_id TEXT PRIMARY KEY,
        roll_no TEXT,
        name TEXT,
        course TEXT,
        class_id TEXT
    )
    """)

    # Ensure class_id column exists
    ensure_class_id_column(cursor)

    conn.commit()
    conn.close()


# ========================= INSERT / UPDATE STUDENT =========================

def add_student(stud_id, roll_no, name, course, class_id):
    """
    👉 Inserts or updates student record
    """

    conn = connect_db()
    cursor = conn.cursor()

    # Normalize all values before saving
    stud_id = normalize_student_id(stud_id)

    roll_no = normalize_roll_no(roll_no)

    name = normalize_name(name)

    course = normalize_course(course)

    class_id = normalize_class_id(class_id)

    # Insert student record
    # If student ID already exists → update data
    cursor.execute("""
    INSERT INTO students (stud_id, roll_no, name, course, class_id)
    VALUES (?, ?, ?, ?, ?)

    ON CONFLICT(stud_id) DO UPDATE SET
        roll_no=excluded.roll_no,
        name=excluded.name,
        course=excluded.course,
        class_id=excluded.class_id
    """, (stud_id, roll_no, name, course, class_id))

    conn.commit()
    conn.close()

    print(f"Student {name} saved successfully")


# ========================= DISPLAY STUDENTS =========================

def show_students():
    """
    👉 Displays all student records
    """

    conn = connect_db()
    cursor = conn.cursor()

    # Fetch all student data
    cursor.execute("""
    SELECT stud_id, roll_no, name, course, class_id
    FROM students
    """)

    rows = cursor.fetchall()

    print("\n--- Student Records ---")
    print("ID\t\tRoll No\t\tName\t\t\tCourse\t\tClass")

    # Display each student row
    for row in rows:
        print(f"{row[0]}\t{row[1]}\t{row[2]}\t{row[3]}\t{row[4]}")

    conn.close()


# ========================= MAIN EXECUTION =========================

# Create table before inserting data
create_table()


# Student data list
# Format:
# (student_id, roll_no, name, course, class_id)
students_data = [

    (5394343, "sl1105", "Om Rajesh Aher", "imca", "L1"),

    (5326588, "sl1102", "Tejas Shridhar Divate", "imca", "L1"),

    (5310224, "sl1106", "Chandrakant", "imca", "D1"),

    (5394331, "fl1101", "Rutuja Bochre", "imca", "L1"),

    (5208231, "sa1108", "Yadnesh Bachav", "Cyber Security", "C1"),

    (5600121, "fa1222", "Satyam Bhagwat", "Cyber Security", "C1"),

    (5326712, "sd1104", "Vaishnavi Gupta", "Data Science", "L1"),

    (5478228, "sd1151", "Gayatri Jadhav", "Data Science", "L1"),
]


# Insert all students into database
for student in students_data:

    add_student(*student)


# Display all stored students
show_students()