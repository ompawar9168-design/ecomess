const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const openCameraBtn = document.getElementById("openCameraBtn");
const captureBtn = document.getElementById("captureBtn");
const retakeBtn = document.getElementById("retakeBtn");
const previewImage = document.getElementById("previewImage");
const previewPlaceholder = document.getElementById("previewPlaceholder");
const fileInput = document.getElementById("fileInput");
const capturedImageInput = document.getElementById("capturedImageInput");

let stream = null;
let capturedImageData = null;

// ---------- helpers ----------
function showPreview(src) {
    previewImage.src = src;
    previewImage.style.display = "block";
    if (previewPlaceholder) {
        previewPlaceholder.style.display = "none";
    }
}

function clearPreview() {
    previewImage.src = "";
    previewImage.style.display = "none";
    if (previewPlaceholder) {
        previewPlaceholder.style.display = "block";
    }
}

function stopCameraStream() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
    }
    if (video) {
        video.srcObject = null;
    }
}

function showErrorMessage(error) {
    console.error("Camera error:", error);

    let message = "Camera access failed. You can still use Choose File to upload an image.";

    if (error && error.name) {
        if (error.name === "NotAllowedError" || error.name === "PermissionDeniedError") {
            message = "Camera permission denied. Please allow camera access in your browser settings, then reload the page.";
        } else if (error.name === "NotFoundError" || error.name === "DevicesNotFoundError") {
            message = "No camera device found. Please connect a camera or use Choose File.";
        } else if (error.name === "NotReadableError" || error.name === "TrackStartError") {
            message = "Camera is being used by another app. Close Zoom/Meet/Camera app and try again.";
        } else if (error.name === "OverconstrainedError" || error.name === "ConstraintNotSatisfiedError") {
            message = "Preferred camera is not available on this device. Try again or use Choose File.";
        } else if (error.name === "SecurityError") {
            message = "Camera access is blocked by browser security settings.";
        }
    }

    alert(message);
}

// ---------- open camera ----------
async function openCamera() {
    stopCameraStream();

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        alert("This browser does not support camera access. Please use Choose File.");
        return;
    }

    try {
        // First try rear camera
        stream = await navigator.mediaDevices.getUserMedia({
            video: {
                facingMode: { ideal: "environment" },
                width: { ideal: 1280 },
                height: { ideal: 720 }
            },
            audio: false
        });
    } catch (firstError) {
        try {
            // Fallback: any available camera
            stream = await navigator.mediaDevices.getUserMedia({
                video: true,
                audio: false
            });
        } catch (secondError) {
            showErrorMessage(secondError || firstError);
            return;
        }
    }

    video.srcObject = stream;
    video.style.display = "block";
    if (canvas) {
        canvas.style.display = "none";
    }

    try {
        await video.play();
    } catch (playError) {
        showErrorMessage(playError);
    }
}

// ---------- capture ----------
function captureFrame() {
    if (!stream) {
        alert("Please open the camera first.");
        return;
    }

    const context = canvas.getContext("2d");
    const originalWidth = video.videoWidth;
    const originalHeight = video.videoHeight;

    if (!originalWidth || !originalHeight) {
        alert("Camera is not ready yet. Please wait a moment and try again.");
        return;
    }

    const maxWidth = 900;
    const scale = maxWidth / originalWidth;

    canvas.width = maxWidth;
    canvas.height = Math.floor(originalHeight * scale);

    context.drawImage(video, 0, 0, canvas.width, canvas.height);

    capturedImageData = canvas.toDataURL("image/jpeg", 0.75);

    if (capturedImageInput) {
        capturedImageInput.value = capturedImageData;
    }

    showPreview(capturedImageData);

    canvas.style.display = "block";
    video.style.display = "none";

    if (fileInput) {
        fileInput.value = "";
    }

    // Optional: stop camera after capture
    stopCameraStream();
}

// ---------- retake ----------
function retakeImage() {
    capturedImageData = null;

    if (capturedImageInput) {
        capturedImageInput.value = "";
    }

    if (fileInput) {
        fileInput.value = "";
    }

    clearPreview();

    openCamera();
}

// ---------- file preview ----------
function handleFilePreview(event) {
    const file = event.target.files[0];
    if (!file) return;

    // Clear captured base64 if file is selected
    capturedImageData = null;
    if (capturedImageInput) {
        capturedImageInput.value = "";
    }

    stopCameraStream();

    const reader = new FileReader();
    reader.onload = function (e) {
        showPreview(e.target.result);
    };
    reader.readAsDataURL(file);
}

// ---------- events ----------
if (openCameraBtn) {
    openCameraBtn.addEventListener("click", openCamera);
}

if (captureBtn) {
    captureBtn.addEventListener("click", captureFrame);
}

if (retakeBtn) {
    retakeBtn.addEventListener("click", retakeImage);
}

if (fileInput) {
    fileInput.addEventListener("change", handleFilePreview);
}

// Stop camera when leaving page
window.addEventListener("beforeunload", stopCameraStream);
document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
        stopCameraStream();
    }
});