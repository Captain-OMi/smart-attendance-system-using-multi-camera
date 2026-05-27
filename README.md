# Smart Attendance System

A face-recognition based student attendance system built with Python, OpenCV, FaceNet, SQLite, Excel, and a small browser-based face image collector.

This project manages student records, collects class-wise face images, generates face embeddings, captures attendance from camera feeds, and exports attendance reports using class timetables.

## Features

- Student database management using SQLite
- Face image collection using webcam
- Browser/mobile face image collector with ZIP download
- Face cropping utility for full-person images
- Face embedding generation using `keras_facenet`
- Real-time attendance capture from one or more cameras
- Class-wise timetable database generation from Excel
- Attendance report generation in Excel
- Optional report filters for student ID, lecture, and date

## Project Structure

```text
Development Phase/
|-- face_dataset/
|   |-- <class_id>/
|       |-- <student_id>/
|           |-- img1.jpg
|           |-- img2.jpg
|           |-- ...
|
|-- Ph_1/
|   |-- Main Stud DataSet/
|   |   |-- manual_student_database.py
|   |   |-- auto_student_database.py
|   |
|   |-- 1st Face data Collection/
|   |   |-- data_collection.py
|   |   |-- crop_student_faces.py
|   |
|   |-- 2nd Image Vectorization, Detection/
|   |   |-- Embading.py
|   |
|   |-- Creating_Students_time_table/
|   |   |-- Time table Maker.py
|   |
|   |-- 3rd Attendence Collection/
|   |   |-- Collect_attendence.py
|   |
|   |-- 4th Display Data (Attendence only)/
|       |-- Desplay_attendence.py
|
|-- Time Tables/
|   |-- <class_id>.db
|
|-- Web_Face_Data_Collector/
|   |-- index.html
|   |-- styles.css
|   |-- app.js
|   |-- run_server.bat
|
|-- students.db
|-- attendanceDB.db
|-- embeddings.npy
|-- labels.npy
|-- haarcascade_frontalface_default.xml
|-- timetable.xlsx
```

## Requirements

- Python 3.10 or newer
- Webcam or mobile camera
- Microsoft Excel or another `.xlsx` viewer

Python packages:

```bash
pip install opencv-python numpy keras-facenet tensorflow scikit-learn openpyxl
```

## Setup

1. Clone or download this repository.
2. Open a terminal in the project root folder.
3. Install the required Python packages.
4. Make sure `haarcascade_frontalface_default.xml` is present in the root folder.
5. Keep the dataset format exactly like this:

```text
face_dataset/<class_id>/<student_id>/imgN.jpg
```

## Recommended Workflow

### 1. Add or Update Students

Run:

```bash
python "Ph_1/Main Stud DataSet/manual_student_database.py"
```

Use this script to add, update, delete, show, and export student records.

### 2. Collect Face Images

Using Python webcam collector:

```bash
python "Ph_1/1st Face data Collection/data_collection.py"
```

Or use the browser-based collector:

```text
Web_Face_Data_Collector/run_server.bat
```

Then open:

```text
http://127.0.0.1:8765
```

The browser collector captures images and downloads a ZIP in this format:

```text
face_dataset/<class_id>/<student_id>/img1.jpg
```

### 3. Crop Face Images if Needed

If images contain full-body photos, crop them to face-only images:

```bash
python "Ph_1/1st Face data Collection/crop_student_faces.py"
```

### 4. Generate Face Embeddings

After adding or changing face images, run:

```bash
python "Ph_1/2nd Image Vectorization, Detection/Embading.py"
```

This creates or updates:

```text
embeddings.npy
labels.npy
```

### 5. Create Timetable Database

Run:

```bash
python "Ph_1/Creating_Students_time_table/Time table Maker.py"
```

Use the Excel timetable file and convert it into:

```text
Time Tables/<class_id>.db
```

### 6. Capture Attendance

Run:

```bash
python "Ph_1/3rd Attendence Collection/Collect_attendence.py"
```

Select camera IDs, class ID, and lecture name. Attendance is saved in:

```text
attendanceDB.db
```

### 7. Generate Attendance Report

Run:

```bash
python "Ph_1/4th Display Data (Attendence only)/Desplay_attendence.py"
```

Class ID is required. Other filters are optional:

```text
Enter class id: L1
Enter student id (optional):
Enter subject/lecture (optional):
Enter date YYYY-MM-DD (optional):
```

Examples:

```text
Class only              -> all students, all recorded dates, all lectures
Class + student ID      -> one student, all recorded dates, all lectures
Class + lecture         -> all students for that lecture
Class + date            -> all students and lectures for that date
Class + lecture + date  -> selected lecture on selected date
```

The generated Excel file opens automatically after saving.

## Main Data Files

| File | Purpose |
| --- | --- |
| `students.db` | Student records |
| `attendanceDB.db` | Captured attendance records |
| `embeddings.npy` | Face embeddings |
| `labels.npy` | Face labels in `class_id_student_id` format |
| `Time Tables/<class_id>.db` | Class timetable database |
| `students.xlsx` | Exported student list |
| `attendance_all_classes.xlsx` | Attendance report output |

## Important Notes

- After adding a new student face folder, run `Embading.py` again.
- If a student ID changes in `students.db`, rename the matching folder in `face_dataset` and regenerate embeddings.
- The attendance report depends on correct timetable data in `Time Tables/<class_id>.db`.
- Camera access may require permissions from Windows or the browser.
- Browser camera access works best on `localhost` or HTTPS.
- `__pycache__` folders are generated automatically and are not required for source code.

## Technology Used

- Python
- OpenCV
- FaceNet / `keras_facenet`
- TensorFlow
- NumPy
- scikit-learn
- SQLite
- OpenPyXL
- HTML, CSS, JavaScript

## Project Status

This is a development-phase academic project for a smart attendance system. The project is functional, but student records, face folders, timetable databases, and embeddings must stay synchronized for accurate attendance results.
