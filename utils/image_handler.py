import os
import uuid
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def generate_unique_filename(filename):
    ext = filename.rsplit(".", 1)[1].lower()
    return f"{uuid.uuid4().hex}.{ext}"


def save_uploaded_file(file, upload_folder):
    if not file:
        return None, "No file received."

    if file.filename == "":
        return None, "No file selected."

    if not allowed_file(file.filename):
        return None, "Only PNG, JPG, JPEG, and WEBP files are allowed."

    safe_name = secure_filename(file.filename)
    unique_filename = generate_unique_filename(safe_name)

    os.makedirs(upload_folder, exist_ok=True)
    file_path = os.path.join(upload_folder, unique_filename)
    file.save(file_path)

    return unique_filename, None