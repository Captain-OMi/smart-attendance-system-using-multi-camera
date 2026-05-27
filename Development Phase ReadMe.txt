Smart Attendance System - Development Phase
===========================================

Project Purpose
---------------
This project is a face-recognition based student attendance system.
It stores student records, collects class-wise face images, creates face
embeddings, captures attendance from camera feeds, and generates attendance
reports using the class timetable.


Main Folder Structure
---------------------
Development Phase/
|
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


Programming Languages And Libraries
-----------------------------------
Python:
Used for student database management, face image collection, face cropping,
embedding generation, attendance capture, timetable conversion, and report
generation.

JavaScript:
Used in Web_Face_Data_Collector to capture face images from a browser/mobile
camera and download them as a zip file.

HTML/CSS:
Used to build the browser interface for mobile/web face data collection.

SQLite:
Used for local databases such as students.db, attendanceDB.db, class timetable
databases, and class attendance databases.

Excel:
Used for timetable input and attendance report output.

OpenCV:
Used for camera access, face detection, and image processing.

FaceNet / keras_facenet:
Used to convert face images into numerical embeddings for recognition.

NumPy:
Used to store embeddings.npy and labels.npy.


Recommended Work Flow
---------------------
1. Add or update students:
   Run Ph_1/Main Stud DataSet/manual_student_database.py.

2. Collect face images:
   Run Ph_1/1st Face data Collection/data_collection.py, or use
   Web_Face_Data_Collector from a browser/mobile phone.

3. Crop full-person images if needed:
   Run Ph_1/1st Face data Collection/crop_student_faces.py.

4. Create/update embeddings:
   Run Ph_1/2nd Image Vectorization, Detection/Embading.py.

5. Create timetable database:
   Run Ph_1/Creating_Students_time_table/Time table Maker.py.

6. Capture attendance:
   Run Ph_1/3rd Attendence Collection/Collect_attendence.py.

7. Generate attendance report:
   Run Ph_1/4th Display Data (Attendence only)/Desplay_attendence.py.


Important Notes
---------------
- face_dataset must follow this format:
  face_dataset/<class_id>/<student_id>/imgN.jpg

- After adding a new student face folder, run Embading.py again.

- If a student ID changes in students.db, rename the matching folder inside
  face_dataset and run Embading.py again.

- __pycache__ folders are generated automatically by Python and are not required
  for the project source code.

- Project paths are handled from the Development Phase folder, so scripts can be
  run from different folders as long as this internal structure remains the same.
