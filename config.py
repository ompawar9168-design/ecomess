import os

class Config:
    SECRET_KEY = "ecomess-secret-key"
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATABASE = os.path.join(BASE_DIR, "database", "ecomess.db")
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads", "scans")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024