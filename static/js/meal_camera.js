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

function showPreview(src) {
    if (previewImage) {
        previewImage.src = src;
        previewImage.style.display = "block";
    }
    if (previewPlaceholder) {
        previewPlaceholder.style.display = "none";
    }
}

function clearPreview() {
    if (previewImage) {
        previewImage.src = "";
        previewImage.style.display = "none";
    }
    if (previewPlaceholder) {
        previewPlaceholder.style.display = "block";
    }
}

function stopCamera() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
    }
    if (video) {
        video.srcObject = null;
    }
}

async function openCamera() {
    stopCamera();

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        alert("Camera not supported. Please use file upload.");
        return;
    }

    try {
        stream = await navigator.mediaDevices.getUserMedia({
            video: {
                facingMode: { ideal: "environment" },
                width: { ideal: 1280 },
                height: { ideal: 720 }
            },
            audio: false
        });

        video.srcObject = stream;
        video.style.display = "block";
        canvas.style.display = "none";

        await video.play();
    } catch (error) {
        console.error(error);
        alert("Camera access denied or not supported on this device. Please use file upload.");
    }
}

function captureImage() {
    if (!stream) {
        alert("Please open camera first.");
        return;
    }

    const width = video.videoWidth;
    const height = video.videoHeight;

    if (!width || !height) {
        alert("Camera not ready yet.");
        return;
    }

    canvas.width = width;
    canvas.height = height;

    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0, width, height);

    const imageData = canvas.toDataURL("image/jpeg", 0.85);

    if (capturedImageInput) {
        capturedImageInput.value = imageData;
    }

    showPreview(imageData);

    if (fileInput) {
        fileInput.value = "";
    }

    stopCamera();
}

function retakeImage() {
    if (capturedImageInput) {
        capturedImageInput.value = "";
    }
    if (fileInput) {
        fileInput.value = "";
    }

    clearPreview();
    openCamera();
}

function handleFilePreview(event) {
    const file = event.target.files[0];
    if (!file) return;

    if (capturedImageInput) {
        capturedImageInput.value = "";
    }

    stopCamera();

    const reader = new FileReader();
    reader.onload = function (e) {
        showPreview(e.target.result);
    };
    reader.readAsDataURL(file);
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

if (fileInput) {
    fileInput.addEventListener("change", handleFilePreview);
}

window.addEventListener("beforeunload", stopCamera);