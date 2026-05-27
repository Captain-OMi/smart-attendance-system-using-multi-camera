import os                    # For file opening operations
import sqlite3               # SQLite database handling
from pathlib import Path     # File path handling

import openpyxl              # Excel file handling


# 📁 Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 📁 Excel timetable file path
EXCEL_FILE = PROJECT_ROOT / "timetable.xlsx"

# 📁 Folder where timetable databases are stored
TIMETABLE_DIR = PROJECT_ROOT / "Time Tables"


# ========================= CREATE EXCEL FILE =========================

def create_excel():
    """
    👉 Creates a blank timetable Excel file
    """

    # Create new Excel workbook
    wb = openpyxl.Workbook()

    # Select active sheet
    sheet = wb.active

    # Rename sheet
    sheet.title = "TimeTable"

    # Create column headers
    sheet["A1"] = "Day"
    sheet["B1"] = "Time"
    sheet["C1"] = "Lecture"

    # Save Excel file
    wb.save(EXCEL_FILE)

    print(f"Excel file created: {EXCEL_FILE}")

    # Automatically open Excel file
    try:
        os.startfile(EXCEL_FILE)

    except OSError as error:
        print(f"Excel file created, but could not open automatically: {error}")


# ========================= CONVERT EXCEL TO DATABASE =========================

def convert_to_db():
    """
    👉 Converts timetable Excel file into SQLite database
    """

    # Get class ID from user
    class_id = input("Enter Class ID: ").strip().upper()

    # Check empty input
    if class_id == "":
        print("Class ID is required.")
        return

    # Check if Excel file exists
    if not EXCEL_FILE.exists():
        print(f"Excel file not found: {EXCEL_FILE}")
        return

    # Create timetable directory if not exists
    TIMETABLE_DIR.mkdir(exist_ok=True)

    # Load Excel workbook
    wb = openpyxl.load_workbook(EXCEL_FILE)

    # Select active sheet
    sheet = wb.active

    # Create database path
    db_path = TIMETABLE_DIR / f"{class_id}.db"

    # Connect to SQLite database
    conn = sqlite3.connect(db_path)

    # Create cursor object
    cursor = conn.cursor()

    # Delete old timetable table if exists
    cursor.execute("DROP TABLE IF EXISTS timetable")

    # Create new timetable table
    cursor.execute("""
        CREATE TABLE timetable (
            day TEXT,
            time TEXT,
            lecture TEXT
        )
    """)

    # Read rows from Excel file
    for row in sheet.iter_rows(min_row=2, values_only=True):

        # Skip empty rows
        if row[0] and row[1] and row[2]:

            # Insert data into database
            cursor.execute(
                "INSERT INTO timetable VALUES (?, ?, ?)",
                row
            )

    # Save changes
    conn.commit()

    # Close database connection
    conn.close()

    print(f"Database saved: {db_path}")


# ========================= SHOW TIMETABLE =========================

def show_timetable():
    """
    👉 Displays saved timetable from database
    """

    # Get class ID
    class_id = input("Enter Class ID: ").strip().upper()

    # Check empty input
    if class_id == "":
        print("Class ID is required.")
        return

    # Create DB path
    db_path = TIMETABLE_DIR / f"{class_id}.db"

    # Check if timetable DB exists
    if not db_path.exists():
        print("No timetable found for this class.")
        return

    # Connect database
    conn = sqlite3.connect(db_path)

    # Create cursor
    cursor = conn.cursor()

    # Fetch all timetable records
    cursor.execute("SELECT * FROM timetable")

    rows = cursor.fetchall()

    print("\n--- Time Table ---")
    print("Day\tTime\tLecture")

    # Display timetable rows
    for row in rows:
        print(f"{row[0]}\t{row[1]}\t{row[2]}")

    # Close database connection
    conn.close()


# ========================= MAIN MENU =========================

def main():
    while True:

        # Display menu
        print("\nEnter Class ID Menu:")
        print("1. Open Excel file to make time table")
        print("2. Convert into Database")
        print("3. Show Time Table")
        print("4. Exit")

        # Get menu choice
        choice = input("Enter choice: ").strip()
        if choice == "1":
            create_excel()
        elif choice == "2":
            convert_to_db()
        elif choice == "3":
            show_timetable()
        elif choice == "4":
            break
        else:
            print("Invalid choice!")


# Run main function only if file executed directly
if __name__ == "__main__":
    main()