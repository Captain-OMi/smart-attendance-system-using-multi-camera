"""Real-time attendance collection."""

import cv2                       # OpenCV for face detection & camera
import difflib                   # For fuzzy matching (suggestions)
import numpy as np               # Numerical operations
from keras_facenet import FaceNet     # FaceNet model
from sklearn.metrics.pairwise import cosine_similarity   # Similarity calculation
import sqlite3                   # Database handling
from datetime import datetime    # Date & time
from pathlib import Path         # File path handling
import logging                   # Logging system


THRESHOLD = 0.75    #Need To Update on Every time


# 📝 System logging setup
logging.basicConfig(
    filename="attendance.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]   # 📁 Project root
ATTENDANCE_DB = PROJECT_ROOT / "attendanceDB.db"     # 📁 Attendance DB
TIMETABLE_DIR = PROJECT_ROOT / "Time Tables"         # 📁 Timetable DB folder
LEGACY_TIMETABLE_DB = PROJECT_ROOT / "timetable.db"  # Older single-class timetable DB


# 🔹 Load trained embeddings and labels
try:
    embeddings = np.load(PROJECT_ROOT / "embeddings.npy")
    labels = np.load(PROJECT_ROOT / "labels.npy")
except Exception as e:
    print("❌ Error loading embeddings:", e)
    exit()


embedder = FaceNet()   # Load FaceNet model

face_cascade = cv2.CascadeClassifier(
    str(PROJECT_ROOT / "haarcascade_frontalface_default.xml")
)   # Load face detector


# 🔹 Normalize text (remove extra spaces + lowercase)
def normalize_text(value):
    return " ".join(str(value or "").strip().lower().split())


# 🔹 Convert string to acronym (e.g. "Cloud Computing" → "cc")
def acronym(value):
    words = re_split_words(value)
    return "".join(word[0] for word in words if word).lower()


# 🔹 Split text into words (remove symbols)
def re_split_words(value):
    cleaned = "".join(ch if ch.isalnum() else " " for ch in str(value))
    return cleaned.split()


# 🔹 Get available classes from timetable folder
def get_available_classes():
    if not TIMETABLE_DIR.exists():
        return []

    return sorted(db_file.stem.upper() for db_file in TIMETABLE_DIR.glob("*.db"))


# 🔹 Get timetable DB path for given class
def get_timetable_db(class_id):
    upper_path = TIMETABLE_DIR / f"{class_id.upper()}.db"
    if timetable_has_lectures(upper_path):
        return upper_path

    lower_path = TIMETABLE_DIR / f"{class_id.lower()}.db"
    if timetable_has_lectures(lower_path):
        return lower_path

    if class_id.upper() == "L1" and timetable_has_lectures(LEGACY_TIMETABLE_DB):
        return LEGACY_TIMETABLE_DB

    return None


def get_timetable_columns(cursor):
    cursor.execute("PRAGMA table_info(timetable)")
    return {row[1] for row in cursor.fetchall()}


def timetable_has_lectures(db_path):
    if not db_path.exists():
        return False

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        columns = get_timetable_columns(cursor)
        lecture_column = "lecture" if "lecture" in columns else "subject"
        cursor.execute(f"SELECT COUNT(*) FROM timetable WHERE {lecture_column} IS NOT NULL")
        return cursor.fetchone()[0] > 0
    except sqlite3.Error:
        return False
    finally:
        conn.close()


# 🔹 Get lecture list for selected class
def get_lectures_for_class(class_id):
    db_path = get_timetable_db(class_id)

    if db_path is None:
        return []

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    columns = get_timetable_columns(cursor)
    lecture_column = "lecture" if "lecture" in columns else "subject"

    cursor.execute(f"SELECT DISTINCT {lecture_column} FROM timetable ORDER BY {lecture_column}")

    lectures = [str(row[0]).strip() for row in cursor.fetchall() if row[0]]

    conn.close()
    return lectures


# 🔹 Suggest similar lecture/class names
def suggest_values(user_value, choices):
    user_value = normalize_text(user_value)

    normalized = {normalize_text(choice): choice for choice in choices}
    suggestions = []

    # Partial match
    for key, choice in normalized.items():
        if user_value and (user_value in key or key in user_value):
            suggestions.append(choice)

    # Acronym match
    for choice in choices:
        choice_acronym = acronym(choice)
        if user_value and (user_value == choice_acronym or choice_acronym.startswith(user_value)):
            suggestions.append(choice)

    # Fuzzy match
    close_keys = difflib.get_close_matches(user_value, list(normalized.keys()), n=5, cutoff=0.45)
    suggestions.extend(normalized[key] for key in close_keys)

    # Remove duplicates
    unique = []
    for suggestion in suggestions:
        if suggestion not in unique:
            unique.append(suggestion)

    return unique[:5]


# 🔹 Ask user for class ID
def prompt_class_id():
    while True:
        class_id = input("Enter class id for this attendance: ").strip().upper()

        if class_id == "":
            print("Class id is required.")
            continue

        if get_timetable_db(class_id) is not None:
            return class_id

        print(f"Class id not found in {TIMETABLE_DIR}")


# 🔹 Ask user for lecture
def prompt_lecture(class_id):
    lectures = get_lectures_for_class(class_id)

    if len(lectures) == 0:
        print(f"No lectures found for class {class_id}")
        return None

    while True:
        lecture = input("Enter lecture for this attendance: ").strip()

        if lecture == "":
            print("Lecture is required.")
            continue

        # Exact match
        for existing_lecture in lectures:
            if (
                normalize_text(existing_lecture) == normalize_text(lecture)
                or normalize_text(existing_lecture) == acronym(lecture)
            ):
                return existing_lecture

        print("Lecture not found. Try exact name.")

        # Suggestions
        suggestions = suggest_values(lecture, lectures)
        if suggestions:
            print("Did you mean:")
            for suggestion in suggestions:
                print(f"- {suggestion}")


# 🔹 Create attendance table if not exists
def create_attendance_table():
    conn = sqlite3.connect(ATTENDANCE_DB)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS captured_attendance (
        stud_id TEXT,
        class_id TEXT,
        time TEXT,
        date TEXT,
        camera_id TEXT,
        subject TEXT,
        UNIQUE(stud_id, class_id, date, subject)
    )
    """)

    conn.commit()
    conn.close()


# 🔹 Convert camera input string → list
def parse_camera_selection(raw_value):
    selected_cameras = []

    for item in raw_value.split(","):
        item = item.strip()

        if item.isdigit():
            selected_cameras.append(int(item))
        else:
            print(f"Invalid camera id skipped: {item}")

    return selected_cameras


# 🔹 Insert attendance into DB
def mark_attendance(class_id, stud_id, cam_id, subject, marked_students):
    session_key = (class_id, stud_id, subject)

    # Avoid duplicate marking
    if session_key in marked_students:
        return

    conn = sqlite3.connect(ATTENDANCE_DB)
    cursor = conn.cursor()

    now = datetime.now()

    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    try:
        cursor.execute("""
        INSERT OR IGNORE INTO captured_attendance
        (stud_id, class_id, time, date, camera_id, subject)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (stud_id, class_id, time, date, cam_id, subject))
    except Exception as e:
        logging.error(f"DB insert error: {e}")

    conn.commit()
    conn.close()

    marked_students.add(session_key)

    logging.info(f"{class_id} | {stud_id} | {subject} marked")


# 🔹 Process each frame (face recognition)
def process_frame(frame, cam_id, selected_class_id, subject, marked_students):

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(gray, 1.1, 4)

    for (x, y, w, h) in faces:

        face = frame[y:y+h, x:x+w]

        face = cv2.resize(face, (160, 160))
        face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)

        try:
            embedding = embedder.embeddings([face])[0]
        except Exception as e:
            print("Embedding error:", e)
            continue

        similarities = cosine_similarity([embedding], embeddings)[0]

        best_match = np.argmax(similarities)
        score = similarities[best_match]

        # 🔥 Threshold check
        if score > THRESHOLD:

            full_label = str(labels[best_match])
            class_id, stud_id = full_label.split("_", 1)

            if normalize_text(class_id) == normalize_text(selected_class_id):
                mark_attendance(class_id, stud_id, cam_id, subject, marked_students)
                name = f"{class_id}-{stud_id}"
            else:
                name = f"{class_id}-{stud_id} skipped"

        else:
            name = "Unknown"

        # Draw result on frame
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

        cv2.putText(frame, name, (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    return frame


# 🔹 Start attendance process
def start_attendance():

    marked_students = set()   # Store already marked students

    selected_input = input("Enter selected camera ids (example: 0,1): ").strip()

    selected_cameras = parse_camera_selection(selected_input)

    if len(selected_cameras) == 0:
        print("No valid camera selected.")
        return

    class_id = prompt_class_id()
    subject = prompt_lecture(class_id)

    if subject is None:
        return

    captures = []

    # Open cameras
    for camera_index in selected_cameras:

        try:
            cap = cv2.VideoCapture(camera_index)
        except Exception as e:
            logging.error(f"Camera init error: {e}")
            continue

        if not cap.isOpened():
            print(f"Camera {camera_index} could not open.")
            continue

        captures.append((f"Cam{camera_index}", cap))


    print("Camera started... Press ESC to stop")

    while True:

        for cam_id, cap in captures:

            ret, frame = cap.read()

            if not ret:
                continue

            frame = process_frame(frame, cam_id, class_id, subject, marked_students)

            cv2.imshow(cam_id, frame)

        # Press ESC to stop
        if cv2.waitKey(1) & 0xFF == 27:
            print("Camera stopped")
            break


    # Release cameras
    for _, cap in captures:
        cap.release()

    cv2.destroyAllWindows()


# 🔹 Initialize DB
create_attendance_table()


# 🔹 Main menu loop
while True:

    print("\n===== ATTENDANCE MENU =====")
    print("1. Start Presenty")
    print("2. Exit")

    choice = input("Enter choice: ").strip()

    if choice == "1":
        start_attendance()

    elif choice == "2":
        print("Exiting program...")
        break

    else:
        logging.warning("Invalid choice")
