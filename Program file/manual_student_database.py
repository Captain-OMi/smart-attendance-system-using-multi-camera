"""
Manual student database manager.

👉 Purpose:
- Add new students
- Update student details
- Delete students
- Show all student records
- Export student data into Excel file
"""

import sqlite3               # SQLite database handling
from pathlib import Path     # File path handling

# 📁 Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 📁 Student database file path
STUDENTS_DB = PROJECT_ROOT / "students.db"

# ========================= DATABASE CONNECTION =========================
#👉 Creates SQLite database connection
def connect_db():
    return sqlite3.connect(STUDENTS_DB)

# ========================= NORMALIZATION FUNCTIONS =========================
#👉 Cleans student ID
def normalize_student_id(value):
    return str(value).strip()

#👉 Cleans and converts roll number to uppercase
def normalize_roll_no(value): 
    return str(value).strip().upper()


def normalize_name(value):
    """
    👉 Cleans and formats student name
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


# ========================= TABLE HANDLING =========================

def ensure_class_id_column(cursor):
    """
    👉 Checks whether class_id column exists
    """

    # Get table column details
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


# ========================= ADD STUDENT =========================

def add_student():
    """
    👉 Adds new student into database
    """

    conn = connect_db()
    cursor = conn.cursor()

    # Take user input
    stud_id = normalize_student_id(input("Enter Student ID: "))

    roll_no = normalize_roll_no(input("Enter Roll No: "))

    name = normalize_name(input("Enter Name: "))

    course = normalize_course(input("Enter Course: "))

    class_id = normalize_class_id(input("Enter Class ID: "))

    try:
        # Insert student data
        cursor.execute("""
        INSERT INTO students (stud_id, roll_no, name, course, class_id)
        VALUES (?, ?, ?, ?, ?)
        """, (stud_id, roll_no, name, course, class_id))

        conn.commit()

        print("Student added successfully")

    # Handle duplicate student ID
    except sqlite3.IntegrityError:
        print("Error: Student ID already exists!")

    conn.close()


# ========================= UPDATE STUDENT ID =========================

def update_student_id():
    """
    👉 Updates wrong student ID with correct ID
    """

    conn = connect_db()
    cursor = conn.cursor()

    # Get old and new student ID
    old_id = normalize_student_id(input("Enter wrong Student ID: "))

    new_id = normalize_student_id(input("Enter correct Student ID: "))

    # Check old ID exists
    cursor.execute(
        "SELECT * FROM students WHERE stud_id=?",
        (old_id,)
    )

    old_record = cursor.fetchone()

    if not old_record:
        print("Wrong Student ID not found.")

        conn.close()
        return

    # Check new ID already exists
    cursor.execute(
        "SELECT * FROM students WHERE stud_id=?",
        (new_id,)
    )

    existing_new_id = cursor.fetchone()

    if existing_new_id:
        print("Correct Student ID already exists. Update cancelled.")

        conn.close()
        return

    # Update student ID
    cursor.execute(
        "UPDATE students SET stud_id=? WHERE stud_id=?",
        (new_id, old_id)
    )

    conn.commit()
    conn.close()

    print(f"Student ID updated: {old_id} -> {new_id}")


# ========================= UPDATE STUDENT FIELD =========================

def update_student_field(field_name, label, normalizer):
    """
    👉 Updates specific student field
    """

    conn = connect_db()
    cursor = conn.cursor()

    # Get user input
    stud_id = normalize_student_id(input("Enter Student ID: "))

    old_value = normalizer(input(f"Enter wrong {label}: "))

    new_value = normalizer(input(f"Enter correct {label}: "))

    # Fetch current database value
    cursor.execute(
        f"SELECT {field_name} FROM students WHERE stud_id=?",
        (stud_id,),
    )

    row = cursor.fetchone()

    # Student not found
    if not row:
        print("Student not found.")

        conn.close()
        return

    current_value = normalizer(row[0])

    # Check wrong value matches DB value
    if current_value != old_value:
        print(f"Wrong {label} does not match current database value: {row[0]}")

        conn.close()
        return

    # Update field value
    cursor.execute(
        f"UPDATE students SET {field_name}=? WHERE stud_id=?",
        (new_value, stud_id),
    )

    conn.commit()
    conn.close()

    print(f"{label} updated successfully.")


# ========================= UPDATE MENU =========================

def update_student():
    """
    👉 Student update menu
    """

    while True:

        # Display update options
        print("\n===== Update Student Data =====")
        print("1. Update Student ID")
        print("2. Update Student Roll")
        print("3. Update Name")
        print("4. Update Course")
        print("5. Update Class")
        print("6. Back")

        choice = input("Enter your choice: ").strip()

        # Update student ID
        if choice == "1":
            update_student_id()

        # Update roll number
        elif choice == "2":
            update_student_field(
                "roll_no",
                "Student Roll",
                normalize_roll_no
            )

        # Update name
        elif choice == "3":
            update_student_field(
                "name",
                "Name",
                normalize_name
            )

        # Update course
        elif choice == "4":
            update_student_field(
                "course",
                "Course",
                normalize_course
            )

        # Update class
        elif choice == "5":
            update_student_field(
                "class_id",
                "Class",
                normalize_class_id
            )

        # Back to main menu
        elif choice == "6":
            break

        else:
            print("Invalid choice! Please try again.")


# ========================= DELETE STUDENT =========================

def remove_student():
    """
    👉 Deletes student from database
    """

    conn = connect_db()
    cursor = conn.cursor()

    # Get student ID
    stud_id = normalize_student_id(
        input("Enter Student ID to delete: ")
    )

    # Check student exists
    cursor.execute(
        "SELECT * FROM students WHERE stud_id=?",
        (stud_id,)
    )

    result = cursor.fetchone()

    if result:

        # Delete student record
        cursor.execute(
            "DELETE FROM students WHERE stud_id=?",
            (stud_id,)
        )

        conn.commit()

        print(f"Student ID {stud_id} deleted successfully")

    else:
        print("Student not found")

    conn.close()


# ========================= SHOW ALL STUDENTS =========================

def show_all_students():
    """
    👉 Displays all student records
    """

    conn = connect_db()
    cursor = conn.cursor()

    # Fetch all students
    cursor.execute("""
    SELECT stud_id, roll_no, name, course, class_id
    FROM students
    """)

    rows = cursor.fetchall()

    # Check if records exist
    if len(rows) == 0:
        print("No student records found.")

    else:
        print("\n--- Student Records ---")
        print("ID\t\tRoll No\t\tName\t\t\tCourse\t\tClass")

        # Display each student row
        for row in rows:
            print(f"{row[0]}\t{row[1]}\t{row[2]}\t{row[3]}\t{row[4]}")

    conn.close()


# ========================= EXPORT TO EXCEL =========================

def export_to_excel():
    """
    👉 Exports student data into Excel file
    """

    from openpyxl import Workbook

    conn = connect_db()
    cursor = conn.cursor()

    # Fetch all student data
    cursor.execute("""
    SELECT stud_id, roll_no, name, course, class_id
    FROM students
    """)

    rows = cursor.fetchall()

    # Check if data exists
    if len(rows) == 0:
        print("No data to export.")

        conn.close()
        return

    # Create workbook
    wb = Workbook()

    ws = wb.active

    # Rename worksheet
    ws.title = "Students Data"

    # Add Excel header row
    ws.append([
        "ID",
        "stud_roll",
        "Name",
        "Course",
        "Class"
    ])

    # Add student rows
    for row in rows:
        ws.append(row)

    # Auto adjust column width
    for column in ws.columns:

        max_length = 0

        for cell in column:

            if cell.value:
                max_length = max(
                    max_length,
                    len(str(cell.value))
                )

        ws.column_dimensions[
            column[0].column_letter
        ].width = max_length + 2

    # Save Excel file
    output_path = PROJECT_ROOT / "students.xlsx"

    wb.save(output_path)

    print(f"Data exported successfully to {output_path}")

    conn.close()


# ========================= MAIN PROGRAM =========================

# Create table before starting menu
create_table()


# Infinite menu loop
while True:

    # Display menu
    print("\n===== Student Management System =====")
    print("1. Add Student")
    print("2. Update Student")
    print("3. Remove Student")
    print("4. Show Student details.")
    print("5. Export to Excel")
    print("6. Exit")

    # Get user choice
    choice = input("Enter your choice: ").strip()

    # Add student
    if choice == "1":
        add_student()

    # Update student
    elif choice == "2":
        update_student()

    # Delete student
    elif choice == "3":
        remove_student()

    # Show student data
    elif choice == "4":
        show_all_students()

    # Export Excel file
    elif choice == "5":
        export_to_excel()

    # Exit program
    elif choice == "6":
        print("Exiting program...")
        break

    # Invalid option
    else:
        print("Invalid choice! Please try again.")