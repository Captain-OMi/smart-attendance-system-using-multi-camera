from pathlib import Path   # Used for handling file paths easily

import cv2                 # OpenCV for image processing
import numpy as np         # Numerical operations (arrays)
from keras_facenet import FaceNet   # FaceNet model for generating embeddings


batch_images = []   # Temporary list to store images
batch_labels = []   # Temporary list to store labels


PROJECT_ROOT = Path(__file__).resolve().parents[2]   # 📁 Project root directory
DATASET_PATH = PROJECT_ROOT / "face_dataset"         # 📁 Dataset folder path
EMBEDDINGS_FILE = PROJECT_ROOT / "embeddings.npy"    # 📁 Output file for embeddings
LABELS_FILE = PROJECT_ROOT / "labels.npy"            # 📁 Output file for labels

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}   # Supported image formats


embedder = FaceNet()   # Load FaceNet model

embeddings = []   # Final embeddings list
labels = []       # Final labels list


# Check if dataset folder exists
if not DATASET_PATH.exists():
    raise FileNotFoundError(f"Face dataset folder not found: {DATASET_PATH}")


# Dataset structure: face_dataset/<class_id>/<student_id>/imgN.jpg
for class_path in sorted(DATASET_PATH.iterdir()):

    if not class_path.is_dir():
        continue

    class_id = class_path.name   # Extract class ID


    for student_path in sorted(class_path.iterdir()):

        if not student_path.is_dir():
            continue

        student_id = student_path.name   # Extract student ID


        for img_path in sorted(student_path.iterdir()):

            # Skip unsupported file formats
            if img_path.suffix.lower() not in IMAGE_EXTENSIONS:
                continue

            img = cv2.imread(str(img_path))   # Read image

            # Skip if image is unreadable
            if img is None:
                print(f"Skipped unreadable image: {img_path}")
                continue


            # Resize image to 160x160 (required by FaceNet)
            img = cv2.resize(img, (160, 160))

            # Convert BGR → RGB (FaceNet expects RGB)
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            batch_images.append(img)   # Store image in batch list

            # Label format: classID_studentID
            batch_labels.append(f"{class_id}_{student_id}")


BATCH_SIZE = 32   # Number of images processed at once


# Process images in batches (better performance)
for i in range(0, len(batch_images), BATCH_SIZE):

    batch = batch_images[i:i+BATCH_SIZE]       # Current batch of images
    batch_lbls = batch_labels[i:i+BATCH_SIZE]  # Corresponding labels

    batch_emb = embedder.embeddings(batch)   # Generate embeddings


    # Store embeddings with labels
    for emb, lbl in zip(batch_emb, batch_lbls):
        embeddings.append(emb)
        labels.append(lbl)


embeddings = np.array(embeddings)   # Convert to NumPy array
labels = np.array(labels)           # Convert to NumPy array


np.save(EMBEDDINGS_FILE, embeddings)   # Save embeddings to file
np.save(LABELS_FILE, labels)           # Save labels to file


print(f"Embeddings saved: {EMBEDDINGS_FILE}")
print(f"Labels saved: {LABELS_FILE}")
print(f"Total face images processed: {len(labels)}")