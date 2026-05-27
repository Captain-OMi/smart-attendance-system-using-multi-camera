"""
Face crop utility for existing full-person images.

👉 Purpose:
This script is used when student folders already contain full-body images,
and we want to convert them into face-only images for better training
in face recognition systems.

👉 What it does:
- Finds student folder
- Detects face in each image
- Crops only face part
- Replaces original image with cropped face
- Keeps backup of original images
"""


import shutil               # Used to copy original images into backup folder
from pathlib import Path    # Used to handle file paths easily
import cv2                  # OpenCV library for image processing and face detection



PROJECT_ROOT = Path(__file__).resolve().parents[2]                  # 📁 Project root directory (2 levels above this file)
FACE_DATASET_DIR = PROJECT_ROOT / "face_dataset"                    # 📁 Folder where all student datasets are stored
CASCADE_PATH = PROJECT_ROOT / "haarcascade_frontalface_default.xml" # 📁 Path of Haar Cascade XML file (used for face detection)
BACKUP_DIR_NAME = "original_full_images_backup"                     # 📁 Name of backup folder (inside each student folder)
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}   # Supported image file formats


# 🔍 Function to find student folders based on student ID
def find_student_folders(student_id):
    matches = []

    # If dataset folder doesn't exist, return empty list
    if not FACE_DATASET_DIR.exists():
        return matches

    # Search for folders matching student_id
    for folder in FACE_DATASET_DIR.rglob(student_id):

        # Ensure:
        # - It is a folder
        # - It is NOT inside backup folder
        if folder.is_dir() and BACKUP_DIR_NAME not in folder.parts:
            matches.append(folder)

    return matches


# 🧭 Function to select folder if multiple folders are found
def choose_student_folder(matches):

    # If only one folder found, return it directly
    if len(matches) == 1:
        return matches[0]

    # If multiple folders found → ask user to choose
    print("\nMultiple folders found for this Student ID:")
    for index, folder in enumerate(matches, start=1):
        print(f"{index}. {folder}")

    while True:
        choice = input("Select folder number: ").strip()

        # Validate input
        if choice.isdigit():
            selected_index = int(choice)

            if 1 <= selected_index <= len(matches):
                return matches[selected_index - 1]

        print("Invalid selection. Please enter a valid number.")


# 📸 Function to get all valid image files in folder
def get_image_files(student_folder):
    return sorted(
        file_path
        for file_path in student_folder.iterdir()
        if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


# 👤 Function to detect largest face in image
def detect_largest_face(face_detector, image):

    # Convert image to grayscale (face detection works better)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Detect faces
    faces = face_detector.detectMultiScale(
        gray,
        scaleFactor=1.3,   # Controls scaling of image
        minNeighbors=5     # Controls detection quality
    )

    # If no face found → return None
    if len(faces) == 0:
        return None

    # Return the largest face (important if multiple faces exist)
    return max(faces, key=lambda face: face[2] * face[3])


# 💾 Function to backup original image before modifying
def backup_original(image_path, backup_dir):

    # Create backup folder if it doesn't exist
    backup_dir.mkdir(exist_ok=True)

    backup_path = backup_dir / image_path.name

    # Copy only if backup doesn't already exist
    if not backup_path.exists():
        shutil.copy2(image_path, backup_path)


# ✂️ Main function: crop faces and replace images
def crop_and_replace_images(student_folder):

    # Get all images from folder
    image_files = get_image_files(student_folder)

    if len(image_files) == 0:
        print("No image files found in this student folder.")
        return

    # Load Haar Cascade model
    face_detector = cv2.CascadeClassifier(str(CASCADE_PATH))

    # Check if model loaded properly
    if face_detector.empty():
        print(f"Face cascade not loaded: {CASCADE_PATH}")
        return

    # Create backup directory path
    backup_dir = student_folder / BACKUP_DIR_NAME

    updated_count = 0   # Count of successfully updated images
    skipped_count = 0   # Count of skipped images

    # Process each image
    for image_path in image_files:

        # Read image
        image = cv2.imread(str(image_path))

        # If image not readable → skip
        if image is None:
            print(f"Skipped unreadable image: {image_path.name}")
            skipped_count += 1
            continue

        # Detect face
        face = detect_largest_face(face_detector, image)

        # If no face found → skip
        if face is None:
            print(f"No face detected: {image_path.name}")
            skipped_count += 1
            continue

        # Extract face coordinates
        x, y, width, height = face

        # Convert image to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Crop face region
        face_image = gray[y:y + height, x:x + width]

        # Backup original image before replacing
        backup_original(image_path, backup_dir)

        # Replace original image with cropped face
        if cv2.imwrite(str(image_path), face_image):
            print(f"Updated: {image_path.name}")
            updated_count += 1
        else:
            print(f"Failed to update: {image_path.name}")
            skipped_count += 1

    # Final summary
    print("\nDone.")
    print(f"Student folder: {student_folder}")
    print(f"Updated images: {updated_count}")
    print(f"Skipped images: {skipped_count}")
    print(f"Original backup: {backup_dir}")


# 🚀 Entry point of program
def main():

    print("===== Student Face Crop Tool =====")
    print("This tool replaces full-person images with face-only images.")
    print("Original images are backed up before replacing.\n")

    # Ask user for student ID
    student_id = input("Enter Student ID: ").strip()

    # Validate input
    if student_id == "":
        print("Student ID is required.")
        return

    # Find matching folders
    matches = find_student_folders(student_id)

    if len(matches) == 0:
        print(f"No folder found for Student ID: {student_id}")
        print(f"Checked inside: {FACE_DATASET_DIR}")
        return

    # Select correct folder
    student_folder = choose_student_folder(matches)

    # Perform face cropping
    crop_and_replace_images(student_folder)


# Run program only if file is executed directly
if __name__ == "__main__":
    main()