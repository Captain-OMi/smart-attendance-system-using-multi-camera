"""
Webcam face data collection tool.

👉 Purpose:
This script captures face-only images from webcam and stores them in:
face_dataset/<class_id>/<student_id>/imgN.jpg
"""


from pathlib import Path    # File path handling

import cv2   # OpenCV for camera + face detection
import os    # File and folder handling


PROJECT_ROOT = Path(__file__).resolve().parents[2]
base_path = str(PROJECT_ROOT / "face_dataset")   # Dataset folder

# Create dataset folder if not exists
if not os.path.exists(base_path):
    os.makedirs(base_path)


# Load Haar Cascade model for face detection
face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)


print("Instructions:")
print("Press 'c' to capture (max 10 images)")
print("Press 'q' to stop student capture")
print("Press ENTER (empty) to go back / exit")


while True:

    # 🔹 Class ID input
    class_id = input("\nEnter Class ID (Press 'ENTER' key to exit): ").strip().upper()

    # Exit program if empty input
    if class_id == "":
        print("Program Ended")
        break

    # Create class folder
    class_path = os.path.join(base_path, class_id)
    os.makedirs(class_path, exist_ok=True)


    while True:

        # 🔹 Student ID input
        student_id = input(f"Enter Student ID for {class_id} (Press 'ENTER' key to go back): ").strip()

        # Go back to class selection
        if student_id == "":
            print("Back to Class Selection")
            break

        # Create student folder
        student_path = os.path.join(class_path, student_id)
        os.makedirs(student_path, exist_ok=True)

        cam = cv2.VideoCapture(1)   # 🎥 Start webcam
        count = 0                  # Image counter

        print("Camera started...")


        while True:

            ret, frame = cam.read()   # Read frame from camera

            # If frame not captured properly → exit loop
            if not ret:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)   # Convert to grayscale

            # Detect faces in frame
            faces = face_detector.detectMultiScale(gray, 1.3, 5)

            face_img = None   # Initialize face image safely


            # If face detected
            if len(faces) > 0:

                x, y, w, h = faces[0]   # Take first detected face

                # Draw rectangle around face
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

                # Crop face region
                face_img = gray[y:y+h, x:x+w]


            # Show camera window
            cv2.imshow('Face Capture', frame)

            key = cv2.waitKey(1)   # Read keyboard input


            # 🔥 Capture image (max 10)
            if key == ord('c'):

                if face_img is not None:

                    count += 1

                    file_name = os.path.join(student_path, f"img{count}.jpg")

                    cv2.imwrite(file_name, face_img)   # Save face image

                    print(f"Saved: {file_name}")


                    # Auto move to next student after 10 images
                    if count == 10:
                        print("10 images captured. Moving to next student...")
                        break

                else:
                    print("No face detected!")


            # 🔴 Stop current student capture
            elif key == ord('q'):
                print("Stopped current student")
                break


        cam.release()           # Release webcam
        cv2.destroyAllWindows() # Close all OpenCV windows


print("Dataset collection completed!")
