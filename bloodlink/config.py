"""
config.py — Application & server configuration
(Python version of application.properties)
"""
import os
import secrets
from pathlib import Path

APP_NAME = "BloodLink"
APP_FULL_NAME = "BloodLink — Smart Blood Donation Management System"
APP_VERSION = "1.0.0"
APP_MODE = "Desktop Application (Python + Flask + HTML/CSS/JavaScript)"

# Server configuration (same port as the Java version: 8080)
HOST = "127.0.0.1"
PORT = int(os.environ.get("BLOODLINK_PORT", "8080"))

# Folder paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "bloodlink.db"          # SQLite database file
SECRET_FILE = DATA_DIR / "secret.key"         # session signing key
TEMPLATE_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

# Upload limit (same as Java: 20MB)
MAX_CONTENT_LENGTH = 20 * 1024 * 1024

# Fixed lists used across the app
BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
MONTH_NAMES = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]
ANALYSIS_YEAR = 2026
FIXED_AREA_ZONE = "Inside Dhaka"


def get_secret_key() -> str:
    """Create the session key once and keep it in data/secret.key."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if SECRET_FILE.exists():
        key = SECRET_FILE.read_text(encoding="utf-8").strip()
        if key:
            return key
    key = secrets.token_hex(32)
    SECRET_FILE.write_text(key, encoding="utf-8")
    return key
