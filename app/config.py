import os
from dotenv import load_dotenv

# Load .env file if it exists (development convenience)
load_dotenv()

# Base Directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "app", "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "app", "templates")

# SQLite Database path
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./attendance.db")

# Upload and encoding directories
UPLOAD_DIR = os.path.join(STATIC_DIR, "uploads")
ENCODINGS_DIR = os.path.join(STATIC_DIR, "encodings")

# Create directories if they don't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(ENCODINGS_DIR, exist_ok=True)

# Attendance Session Rules (minutes from session start)
PRESENT_LIMIT_MINUTES = int(os.getenv("PRESENT_LIMIT_MINUTES", "10"))
LATE_LIMIT_MINUTES = int(os.getenv("LATE_LIMIT_MINUTES", "30"))

# Face recognition settings
FACE_SIMILARITY_THRESHOLD = float(os.getenv("FACE_SIMILARITY_THRESHOLD", "0.6"))
