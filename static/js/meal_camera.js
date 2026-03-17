let stream = null;

const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const previewImage = document.getElementById("previewImage");
const openCameraBtn = document.getElementById("openCameraBtn");
const captureBtn = document.getElementById("captureBtn");
const retakeBtn = document.getElementById("retakeBtn");
const capturedImageInput = document.getElementById("capturedImageInput");
const fileInput = document.getElementById("fileInput");

async function openCamera() {
    try {
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            alert("Camera is not supported on this device/browser.");
            return;
        }

        if (stream) {
            stopCamera();
        }

        stream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: "environment" },
            audio: false
        });

        video.srcObject = stream;
        video.style.display = "block";
        previewImage.style.display = "none";
    } catch (error) {
        console.error("Camera error:", error);
        alert("Unable to access camera. Please allow permission or use file upload.");
    }
}

function captureImage() {
    if (!stream) {
        alert("Please open camera first.");
        return;
    }

    const context = canvas.getContext("2d");
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;

    context.drawImage(video, 0, 0, canvas.width, canvas.height);

    const imageData = canvas.toDataURL("image/jpeg", 0.9);
    capturedImageInput.value = imageData;

    previewImage.src = imageData;
    previewImage.style.display = "block";
    video.style.display = "none";

    if (fileInput) {
        fileInput.value = "";
    }
}

function retakeImage() {
    capturedImageInput.value = "";
    previewImage.src = "";
    previewImage.style.display = "none";
    video.style.display = "block";
}

function stopCamera() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
    }
}

if (openCameraBtn) {
    openCameraBtn.addEventListener("click", openCamera);
}

if (captureBtn) {
    captureBtn.addEventListener("click", captureImage);
}

if (retakeBtn) {
    retakeBtn.addEventListener("click", retakeImage);
}

window.addEventListener("beforeunload", stopCamera);