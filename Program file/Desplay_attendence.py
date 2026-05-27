"""
Attendance display and Excel report generator.

👉 Purpose:
- Fetch captured attendance (from database)
- Use student database (students.db)
- Use timetable (lecture timing)

👉 Combine all:
- Generate final validated attendance report
- Export it into Excel file
"""

# ========================= IMPORTS =========================

import os        # For file handling (open, save, access files)
import re        # For text cleaning using regular expressions
import difflib   # For suggestion system (similar text matching)
import sqlite3   # For database operations (read/write data)

from datetime import datetime   # For date and time handling
from pathlib import Path        # For working with file paths in structured way


# Excel file creation and styling
from openpyxl import Workbook                    # To create Excel workbook
from openpyxl.styles import Alignment, Font, PatternFill   # For styling Excel cells


# ========================= PATH SETUP =========================

# Project root directory (main folder)
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Main databases
ATTENDANCE_DB = PROJECT_ROOT / "attendanceDB.db"   # captured attendance
STUDENTS_DB = PROJECT_ROOT / "students.db"         # student details
FACE_DATASET_DIR = PROJECT_ROOT / "face_dataset"   # student folders
TIMETABLE_DIR = PROJECT_ROOT / "Time Tables"       # timetable DB
LEGACY_TIMETABLE_DB = PROJECT_ROOT / "timetable.db"  # older single-class timetable DB


# ========================= HELPER FUNCTIONS =========================

def safe_filename(value):
    """
    👉 Removes invalid characters and creates a safe filename
    Example: "Cloud Computing" → "Cloud_Computing"
    """
    return re.sub(r"[^A-Za-z0-9_-]+", "_", value).strip("_")


def normalize_text(value):
    """
    👉 Cleans text (for case-insensitive comparison)
    """
    return " ".join(str(value or "").strip().lower().split())


def matches_filter(value, filter_value, exact=False):
    """
    👉 Used for filtering
    Example:
    - exact=True → exact match
    - exact=False → partial match allowed
    """
    if filter_value == "":
        return True

    value = normalize_text(value)
    filter_value = normalize_text(filter_value)

    if exact:
        return value == filter_value

    return filter_value in value


def acronym(value):
    words = re.split(r"[^A-Za-z0-9]+", str(value))
    return "".join(word[0] for word in words if word).lower()

# ========================= DATABASE CONNECTION =========================

def get_connection(db_path):
    """👉 Creates a SQLite connection to the given database"""
    return sqlite3.connect(db_path)


def table_exists(cursor, table_name):
    """👉 Checks whether the table exists in the database"""
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,),
    )
    return cursor.fetchone() is not None


# ========================= VIEW RAW ATTENDANCE =========================

def show_captured_attendance():
    """
    👉 Displays raw attendance directly from the database
    (no filtering / no processing)
    """
    if not ATTENDANCE_DB.exists():
        print("attendanceDB.db not found.")
        return

    conn = get_connection(ATTENDANCE_DB)
    cursor = conn.cursor()

    # Check if table exists
    if not table_exists(cursor, "captured_attendance"):
        print("captured_attendance table not found.")
        conn.close()
        return

    # Fetch data
    cursor.execute("""
    SELECT stud_id, class_id, time, date, camera_id, subject
    FROM captured_attendance
    ORDER BY date, class_id, subject, time
    """)

    rows = cursor.fetchall()

    print("\n--- Captured Attendance Records ---")
    for row in rows:
        print(row)

    conn.close()


# ========================= TIMETABLE HANDLING =========================

def get_timetable_source(class_id):
    """
    👉 Finds the timetable database for the given class
    """

    # Create timetable DB path using class ID
    class_db = TIMETABLE_DIR / f"{class_id.upper()}.db"

    # Check if timetable DB exists
    if timetable_has_rows(class_db):
        return class_db, "timetable"

    if class_id.upper() == "L1" and timetable_has_rows(LEGACY_TIMETABLE_DB):
        return LEGACY_TIMETABLE_DB, "timetable"

    # Return None if DB not found
    return None, None


def get_timetable_columns(cursor, table_name):
    cursor.execute(f"PRAGMA table_info({table_name})")
    return {row[1] for row in cursor.fetchall()}


def timetable_has_rows(db_path):
    if not db_path.exists():
        return False

    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM timetable")
        return cursor.fetchone()[0] > 0
    except sqlite3.Error:
        return False
    finally:
        conn.close()


def get_subject_time_slot(class_id, subject, attendance_date):
    """
    👉 Gets lecture timing (time slot) from timetable
    """

    # Get timetable database path
    timetable_db, table_name = get_timetable_source(class_id)

    # Stop if timetable not found
    if timetable_db is None:
        raise FileNotFoundError("Timetable not found")

    # Convert date → day name
    # Example: 2026-05-01 → Friday
    day_name = datetime.strptime(attendance_date, "%Y-%m-%d").strftime("%A")

    conn = get_connection(timetable_db)
    cursor = conn.cursor()

    columns = get_timetable_columns(cursor, table_name)
    time_column = "time" if "time" in columns else "time_slot"
    lecture_column = "lecture" if "lecture" in columns else "subject"

    # Fetch lecture timings for that day
    cursor.execute(
        f"""
        SELECT {time_column}, {lecture_column}
        FROM {table_name}
        WHERE lower(day)=lower(?)
        """,
        (day_name,),
    )

    rows = cursor.fetchall()

    conn.close()

    # Find matching lecture name
    for time_slot, table_subject in rows:

        # Compare normalized text
        if (
            normalize_text(table_subject) == normalize_text(subject)
            or acronym(table_subject) == normalize_text(subject)
            or normalize_text(table_subject) == acronym(subject)
            or acronym(table_subject) == acronym(subject)
        ):
            return time_slot

    # Return None if lecture not found
    return None


def subject_matches(saved_subject, filter_subject):
    if filter_subject == "":
        return True

    return (
        normalize_text(saved_subject) == normalize_text(filter_subject)
        or acronym(saved_subject) == normalize_text(filter_subject)
        or normalize_text(saved_subject) == acronym(filter_subject)
        or acronym(saved_subject) == acronym(filter_subject)
    )


def get_timetable_entries_for_date(class_id, attendance_date):
    timetable_db, table_name = get_timetable_source(class_id)

    if timetable_db is None:
        raise FileNotFoundError("Timetable not found")

    day_name = datetime.strptime(attendance_date, "%Y-%m-%d").strftime("%A")

    conn = get_connection(timetable_db)
    cursor = conn.cursor()

    columns = get_timetable_columns(cursor, table_name)
    time_column = "time" if "time" in columns else "time_slot"
    lecture_column = "lecture" if "lecture" in columns else "subject"

    cursor.execute(
        f"""
        SELECT {time_column}, {lecture_column}
        FROM {table_name}
        WHERE lower(day)=lower(?)
        ORDER BY {time_column}, {lecture_column}
        """,
        (day_name,),
    )

    rows = cursor.fetchall()
    conn.close()

    return [(str(time_slot), str(lecture)) for time_slot, lecture in rows]


# ========================= TIME VALIDATION =========================

def is_time_in_slot(captured_time, time_slot):
    """
    👉 Checks whether the captured time is inside the lecture time slot
    """

    # Split time slot into start and end time
    # Example: "10:00-11:00"
    start_raw, end_raw = time_slot.split("-")

    # Convert start time string → time object
    start_time = datetime.strptime(start_raw.strip(), "%H:%M").time()

    # Convert end time string → time object
    end_time = datetime.strptime(end_raw.strip(), "%H:%M").time()

    # Convert captured attendance time → time object
    # Example: "10:15:20"
    current_time = datetime.strptime(captured_time, "%H:%M:%S").time()

    # Return True if current time is inside lecture slot
    return start_time <= current_time <= end_time


# ========================= STUDENT DATA =========================

def get_student_details():
    """
    👉 Fetches complete student information from students.db
    """

    # Create database connection
    conn = get_connection(STUDENTS_DB)

    # Create cursor object to execute SQL queries
    cursor = conn.cursor()

    # Fetch student details from students table
    cursor.execute(
        "SELECT stud_id, roll_no, name, course, class_id FROM students"
    )

    # Store all fetched rows
    rows = cursor.fetchall()

    # Close database connection
    conn.close()

    # Convert fetched data into dictionary format
    return {

        # Student ID becomes main dictionary key
        str(stud_id): {

            # Store student details
            "roll_no": roll_no,
            "name": name,
            "course": course,
            "class_id": class_id,
        }

        # Loop through all database rows
        for stud_id, roll_no, name, course, class_id in rows
    }


# ========================= CORE LOGIC =========================

def build_attendance_rows(class_id, subject, attendance_date):
    """
    👉 Builds final attendance rows
    (Present / Absent logic)
    """

    # Get lecture time slot from timetable
    time_slot = get_subject_time_slot(class_id, subject, attendance_date)

    # Fetch student details only for the selected class
    student_details = {
        stud_id: details
        for stud_id, details in get_student_details().items()
        if normalize_text(details["class_id"]) == normalize_text(class_id)
    }

    # Connect to attendance database
    conn = get_connection(ATTENDANCE_DB)

    # Create cursor for SQL queries
    cursor = conn.cursor()

    # Fetch captured attendance for selected class, subject, and date
    cursor.execute("""
    SELECT stud_id, time, camera_id
    FROM captured_attendance
    WHERE class_id=? AND subject=? AND date=?
    """, (class_id, subject, attendance_date))

    # Convert fetched data into dictionary
    # Format:
    # {
    #   "101": ("101", "10:05:20", "Cam0")
    # }
    captured = {row[0]: row for row in cursor.fetchall()}

    # Close database connection
    conn.close()

    rows = []   # Final attendance rows list

    # Loop through all students
    for stud_id, details in student_details.items():

        # Default attendance status
        presenty = "Absent"

        # Check if student attendance was captured
        if stud_id in captured:

            # Get captured time
            captured_time = captured[stud_id][1]

            # Check if captured time is inside lecture slot
            if time_slot and is_time_in_slot(captured_time, time_slot):

                # Mark student present
                presenty = "Present"

        # Add final row
        rows.append((
            stud_id,
            details["roll_no"],
            details["name"],
            presenty,
            class_id,
            subject,
            attendance_date,
        ))

    # Return all attendance rows
    return rows


def get_attendance_dates(class_id, attendance_date):
    if attendance_date:
        return [attendance_date]

    conn = get_connection(ATTENDANCE_DB)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT DISTINCT date
        FROM captured_attendance
        WHERE class_id=?
        ORDER BY date
        """,
        (class_id,),
    )

    dates = [row[0] for row in cursor.fetchall()]
    conn.close()

    return dates


def get_captured_records(class_id, dates):
    if len(dates) == 0:
        return []

    placeholders = ",".join("?" for _ in dates)

    conn = get_connection(ATTENDANCE_DB)
    cursor = conn.cursor()

    cursor.execute(
        f"""
        SELECT stud_id, subject, date, time, camera_id
        FROM captured_attendance
        WHERE class_id=? AND date IN ({placeholders})
        ORDER BY date, subject, time
        """,
        [class_id, *dates],
    )

    rows = cursor.fetchall()
    conn.close()

    return rows


def build_sessions(class_id, subject, dates, captured_records):
    sessions = []

    for attendance_date in dates:
        day_sessions = []

        for time_slot, lecture in get_timetable_entries_for_date(class_id, attendance_date):
            if subject_matches(lecture, subject):
                day_sessions.append((attendance_date, lecture, time_slot))

        for _, captured_subject, captured_date, _, _ in captured_records:
            if captured_date != attendance_date or not subject_matches(captured_subject, subject):
                continue

            already_exists = any(
                existing_date == captured_date and subject_matches(existing_lecture, captured_subject)
                for existing_date, existing_lecture, _ in day_sessions
            )

            if not already_exists:
                day_sessions.append((captured_date, captured_subject, ""))

        sessions.extend(day_sessions)

    return sessions


def find_captured_student(captured_records, stud_id, lecture, attendance_date, time_slot):
    for captured_stud_id, captured_subject, captured_date, captured_time, camera_id in captured_records:
        if str(captured_stud_id) != str(stud_id):
            continue

        if captured_date != attendance_date:
            continue

        if not subject_matches(captured_subject, lecture):
            continue

        if time_slot and not is_time_in_slot(captured_time, time_slot):
            continue

        return captured_time, camera_id

    return "", ""


def build_attendance_rows(class_id, student_id, subject, attendance_date):
    student_details = {
        stud_id: details
        for stud_id, details in get_student_details().items()
        if normalize_text(details["class_id"]) == normalize_text(class_id)
    }

    if student_id:
        student_details = {
            stud_id: details
            for stud_id, details in student_details.items()
            if str(stud_id) == str(student_id)
        }

    dates = get_attendance_dates(class_id, attendance_date)
    captured_records = get_captured_records(class_id, dates)
    sessions = build_sessions(class_id, subject, dates, captured_records)

    rows = []

    for session_date, lecture, time_slot in sessions:
        for stud_id, details in student_details.items():
            captured_time, camera_id = find_captured_student(
                captured_records,
                stud_id,
                lecture,
                session_date,
                time_slot,
            )

            rows.append((
                stud_id,
                details["roll_no"],
                details["name"],
                "Present" if captured_time else "Absent",
                class_id,
                lecture,
                session_date,
                time_slot,
                captured_time,
                camera_id,
            ))

    return rows


# ========================= EXCEL EXPORT =========================

def export_to_excel(rows, class_id, student_id, subject, attendance_date):
    """
    👉 Creates Excel attendance report
    """

    # Create new Excel workbook
    wb = Workbook()

    # Select active worksheet
    ws = wb.active

    # Add table header row
    ws.append([
        "ID",
        "Roll",
        "Name",
        "Status",
        "Class",
        "Lecture",
        "Date",
        "Time Slot",
        "Captured Time",
        "Camera"
    ])

    # Add attendance data rows
    for row in rows:
        ws.append(row)

    # Create Excel file name
    # Example: L1_Cloud Computing_2026-05-06.xlsx
    student_part = student_id if student_id else "ALL_STUDENTS"
    subject_part = safe_filename(subject) if subject else "ALL_LECTURES"
    date_part = attendance_date if attendance_date else "ALL_DATES"
    filename = f"{class_id}_{student_part}_{subject_part}_{date_part}.xlsx"

    # Create full file path
    path = PROJECT_ROOT / filename

    # Save Excel file
    wb.save(path)

    # Display save location
    print(f"Excel saved: {path}")

    try:
        os.startfile(path)
    except OSError as error:
        print(f"Excel saved, but could not open automatically: {error}")


def validate_report_inputs(class_id, subject, attendance_date):
    if attendance_date:
        try:
            datetime.strptime(attendance_date, "%Y-%m-%d")
        except ValueError:
            print("Invalid date format. Use YYYY-MM-DD, for example 2026-05-07.")
            return False

    return True


def prompt_required_class_id():
    while True:
        class_id = input("Enter class id: ").strip().upper()

        if class_id:
            return class_id

        print("Please enter class id.")


# ========================= MAIN MENU =========================

while True:
    print("\n===== Attendance Report Menu =====")
    print("1. Show captured attendance")
    print("2. Generate Excel report")
    print("3. Exit")

    choice = input("Enter choice: ").strip()

    if choice == "1":
        show_captured_attendance()

    elif choice == "2":
        class_id = prompt_required_class_id()
        student_id = input("Enter student id (optional): ").strip()
        subject = input("Enter subject/lecture (optional): ").strip()
        date = input("Enter date YYYY-MM-DD (optional): ").strip()

        if not validate_report_inputs(class_id, subject, date):
            continue

        try:
            rows = build_attendance_rows(class_id, student_id, subject, date)
            if len(rows) == 0:
                print("No matching attendance data found.")
                continue

            export_to_excel(rows, class_id, student_id, subject, date)
        except FileNotFoundError as error:
            print(f"Error: {error}")
            print("Create or convert timetable database for this class first.")

    elif choice == "3":
        break

    else:
        print("Invalid choice")
