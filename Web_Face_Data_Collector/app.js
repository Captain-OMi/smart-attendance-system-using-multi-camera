// Browser-based face data collector.
// Captures camera frames and downloads a zip using:
// face_dataset/<class_id>/<student_id>/imgN.jpg
const MAX_IMAGES = 10;
const classInput = document.getElementById("classId");
const studentInput = document.getElementById("studentId");
const video = document.getElementById("camera");
const canvas = document.getElementById("canvas");
const cameraMode = document.getElementById("cameraMode");
const cameraStage = document.querySelector(".camera-stage");
const statusText = document.getElementById("status");
const counter = document.getElementById("counter");
const thumbStrip = document.getElementById("thumbStrip");
const startCameraButton = document.getElementById("startCamera");
const switchCameraButton = document.getElementById("switchCamera");
const captureButton = document.getElementById("capturePhoto");
const resetStudentButton = document.getElementById("resetStudent");
const downloadZipButton = document.getElementById("downloadZip");

let stream = null;
let captures = [];

function cleanValue(value) {
  return value.trim().replace(/[^A-Za-z0-9_-]/g, "_");
}

function currentClassId() {
  return cleanValue(classInput.value).toUpperCase();
}

function currentStudentId() {
  return cleanValue(studentInput.value);
}

function setStatus(message, isError = false) {
  statusText.textContent = message;
  statusText.style.color = isError ? "#b42318" : "#167a4a";
}

function updateCounter() {
  counter.textContent = `${captures.length} / ${MAX_IMAGES}`;
  captureButton.disabled = !stream || captures.length >= MAX_IMAGES;
  downloadZipButton.disabled = captures.length === 0;
}

function renderThumbs() {
  thumbStrip.innerHTML = "";

  captures.forEach((capture, index) => {
    const item = document.createElement("div");
    item.className = "thumb";

    const image = document.createElement("img");
    image.src = URL.createObjectURL(capture.blob);
    image.alt = capture.name;

    const label = document.createElement("span");
    label.textContent = `img${index + 1}.jpg`;

    item.append(image, label);
    thumbStrip.appendChild(item);
  });
}

async function startCamera() {
  stopCamera();

  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: {
        facingMode: { ideal: cameraMode.value },
        width: { ideal: 1280 },
        height: { ideal: 960 }
      },
      audio: false
    });

    video.srcObject = stream;
    cameraStage.classList.add("active");
    setStatus(`${cameraMode.options[cameraMode.selectedIndex].text} started.`);
    updateCounter();
  } catch (error) {
    setStatus(`Camera failed: ${error.message}`, true);
  }
}

function stopCamera() {
  if (!stream) {
    return;
  }

  stream.getTracks().forEach((track) => track.stop());
  stream = null;
  video.srcObject = null;
  captureButton.disabled = true;
}

function switchCamera() {
  cameraMode.value = cameraMode.value === "user" ? "environment" : "user";
  startCamera();
}

async function capturePhoto() {
  const classId = currentClassId();
  const studentId = currentStudentId();

  if (!classId || !studentId) {
    setStatus("Class ID and Student ID are required.", true);
    return;
  }

  if (!stream) {
    setStatus("Start camera first.", true);
    return;
  }

  if (captures.length >= MAX_IMAGES) {
    setStatus("10 images already captured for this student.", true);
    return;
  }

  const grayscaleCanvas = createGrayscaleFrameCanvas();

  grayscaleCanvas.toBlob((blob) => {
    if (!blob) {
      setStatus("Capture failed.", true);
      return;
    }

    const imageNumber = captures.length + 1;
    captures.push({
      name: `face_dataset/${classId}/${studentId}/img${imageNumber}.jpg`,
      blob
    });

    renderThumbs();
    updateCounter();
    setStatus(`Captured img${imageNumber}.jpg`);
  }, "image/jpeg", 0.92);
}

function createGrayscaleFrameCanvas() {
  const sourceWidth = video.videoWidth || 640;
  const sourceHeight = video.videoHeight || 480;
  const output = document.createElement("canvas");
  output.width = sourceWidth;
  output.height = sourceHeight;
  const outputContext = output.getContext("2d");
  outputContext.drawImage(video, 0, 0, sourceWidth, sourceHeight);

  const imageData = outputContext.getImageData(0, 0, output.width, output.height);
  const pixels = imageData.data;
  for (let index = 0; index < pixels.length; index += 4) {
    const gray = Math.round(
      pixels[index] * 0.299 +
      pixels[index + 1] * 0.587 +
      pixels[index + 2] * 0.114
    );
    pixels[index] = gray;
    pixels[index + 1] = gray;
    pixels[index + 2] = gray;
  }
  outputContext.putImageData(imageData, 0, 0);
  return output;
}

function resetStudent() {
  captures = [];
  studentInput.value = "";
  renderThumbs();
  updateCounter();
  setStatus("Ready for next student.");
}

async function downloadZip() {
  const classId = currentClassId();
  const studentId = currentStudentId();

  if (!classId || !studentId || captures.length === 0) {
    setStatus("Capture images first.", true);
    return;
  }

  const files = [];
  for (const capture of captures) {
    files.push({
      name: capture.name,
      bytes: new Uint8Array(await capture.blob.arrayBuffer())
    });
  }

  const zipBlob = createZip(files);
  const link = document.createElement("a");
  const url = URL.createObjectURL(zipBlob);
  link.href = url;
  link.download = `face_dataset_${classId}_${studentId}.zip`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
  setStatus("Zip downloaded.");
}

function crc32(bytes) {
  let crc = 0xffffffff;
  for (const byte of bytes) {
    crc ^= byte;
    for (let bit = 0; bit < 8; bit += 1) {
      crc = (crc >>> 1) ^ (0xedb88320 & -(crc & 1));
    }
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function uint16(value) {
  return [value & 255, (value >>> 8) & 255];
}

function uint32(value) {
  return [
    value & 255,
    (value >>> 8) & 255,
    (value >>> 16) & 255,
    (value >>> 24) & 255
  ];
}

function encodeText(value) {
  return new TextEncoder().encode(value);
}

function dosDateTime(date) {
  const time = (
    (date.getHours() << 11) |
    (date.getMinutes() << 5) |
    Math.floor(date.getSeconds() / 2)
  );
  const day = (
    ((date.getFullYear() - 1980) << 9) |
    ((date.getMonth() + 1) << 5) |
    date.getDate()
  );
  return { time, day };
}

function pushBytes(target, bytes) {
  for (const byte of bytes) {
    target.push(byte);
  }
}

function createZip(files) {
  const output = [];
  const centralDirectory = [];
  const now = dosDateTime(new Date());

  for (const file of files) {
    const nameBytes = encodeText(file.name);
    const checksum = crc32(file.bytes);
    const offset = output.length;

    pushBytes(output, uint32(0x04034b50));
    pushBytes(output, uint16(20));
    pushBytes(output, uint16(0));
    pushBytes(output, uint16(0));
    pushBytes(output, uint16(now.time));
    pushBytes(output, uint16(now.day));
    pushBytes(output, uint32(checksum));
    pushBytes(output, uint32(file.bytes.length));
    pushBytes(output, uint32(file.bytes.length));
    pushBytes(output, uint16(nameBytes.length));
    pushBytes(output, uint16(0));
    pushBytes(output, nameBytes);
    pushBytes(output, file.bytes);

    pushBytes(centralDirectory, uint32(0x02014b50));
    pushBytes(centralDirectory, uint16(20));
    pushBytes(centralDirectory, uint16(20));
    pushBytes(centralDirectory, uint16(0));
    pushBytes(centralDirectory, uint16(0));
    pushBytes(centralDirectory, uint16(now.time));
    pushBytes(centralDirectory, uint16(now.day));
    pushBytes(centralDirectory, uint32(checksum));
    pushBytes(centralDirectory, uint32(file.bytes.length));
    pushBytes(centralDirectory, uint32(file.bytes.length));
    pushBytes(centralDirectory, uint16(nameBytes.length));
    pushBytes(centralDirectory, uint16(0));
    pushBytes(centralDirectory, uint16(0));
    pushBytes(centralDirectory, uint16(0));
    pushBytes(centralDirectory, uint16(0));
    pushBytes(centralDirectory, uint32(0));
    pushBytes(centralDirectory, uint32(offset));
    pushBytes(centralDirectory, nameBytes);
  }

  const centralOffset = output.length;
  pushBytes(output, centralDirectory);
  pushBytes(output, uint32(0x06054b50));
  pushBytes(output, uint16(0));
  pushBytes(output, uint16(0));
  pushBytes(output, uint16(files.length));
  pushBytes(output, uint16(files.length));
  pushBytes(output, uint32(centralDirectory.length));
  pushBytes(output, uint32(centralOffset));
  pushBytes(output, uint16(0));

  return new Blob([new Uint8Array(output)], { type: "application/zip" });
}

startCameraButton.addEventListener("click", startCamera);
switchCameraButton.addEventListener("click", switchCamera);
captureButton.addEventListener("click", capturePhoto);
resetStudentButton.addEventListener("click", resetStudent);
downloadZipButton.addEventListener("click", downloadZip);
classInput.addEventListener("input", updateCounter);
studentInput.addEventListener("input", updateCounter);
cameraMode.addEventListener("change", () => {
  if (stream) {
    startCamera();
  }
});
