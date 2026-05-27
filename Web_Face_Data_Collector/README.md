# Web Face Data Collector

This static website captures face images and downloads a zip in this structure:

```text
face_dataset/<class_id>/<student_id>/img1.jpg
face_dataset/<class_id>/<student_id>/img2.jpg
...
```

## Local Test

Double-click:

```text
run_server.bat
```

Then open:

```text
http://127.0.0.1:8765
```

Browser camera access works on `localhost`. Opening `index.html` directly may block the camera in some browsers.

## Friend Workflow

Host this folder as a static website using GitHub Pages, Netlify, Vercel, or any HTTPS hosting.

Your friend should:

1. Open the website link on phone.
2. Enter class id and student id.
3. Tap `Start Camera`.
4. Capture 10 images.
5. Tap `Download Zip`.
6. Send the downloaded zip to you.

After receiving the zip:

1. Unzip it.
2. Merge the `face_dataset` folder into the main project `face_dataset` folder.
3. Run `Embading.py` again.
