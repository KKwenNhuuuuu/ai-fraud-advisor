
import os
from pathlib import Path

from dotenv import load_dotenv


# ============================================================
# PROJECT PATHS
# ============================================================

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent

# Load environment variables from project root
load_dotenv(PROJECT_ROOT / ".env")


# ============================================================
# APPLICATION SETTINGS
# ============================================================

APP_NAME = "MOMO50M Anti-Fraud Advisor"
APP_VERSION = "1.0.0"

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))


# ============================================================
# OLLAMA SETTINGS
# ============================================================

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://127.0.0.1:11434"
).rstrip("/")

MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5")

OLLAMA_TIMEOUT = float(
    os.getenv("OLLAMA_TIMEOUT", "12")
)


# ============================================================
# GEMINI SETTINGS
# ============================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)

GEMINI_TIMEOUT = float(
    os.getenv("GEMINI_TIMEOUT", "15")
)


# ============================================================
# MACHINE LEARNING MODEL PATHS
# ============================================================

MODEL_DIR = BACKEND_DIR / "models"

TEXT_CLASSIFIER_DIR = MODEL_DIR / "text_classifier"
URL_CLASSIFIER_DIR = MODEL_DIR / "url_classifier"


# ============================================================
# DETECTION SETTINGS
# ============================================================

DEFAULT_RISK_THRESHOLD = 0.5

ENABLE_TEXT_CLASSIFIER = os.getenv(
    "ENABLE_TEXT_CLASSIFIER",
    "false"
).lower() == "true"

ENABLE_URL_CLASSIFIER = os.getenv(
    "ENABLE_URL_CLASSIFIER",
    "false"
).lower() == "true"
# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AQ.Ab8RN6Ln03NGE9wDRv_VTpzKxISzYxpKzPtivID54e01KQ3-3w")
# GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
# GEMINI_TIMEOUT = float(os.getenv("GEMINI_TIMEOUT", "15"))