import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_VISION_MODEL = os.getenv("GROQ_VISION_MODEL", "qwen/qwen3.8-27b")
GROQ_TEXT_MODEL = os.getenv("GROQ_TEXT_MODEL", "qwen/qwen3.8-27b")
BASE_CURRENCY = os.getenv("BASE_CURRENCY", "USD").upper()
HIGH_VALUE_THRESHOLD_USD = float(os.getenv("HIGH_VALUE_THRESHOLD_USD", "500"))
EXCESSIVE_TIP_PERCENT = float(os.getenv("EXCESSIVE_TIP_PERCENT", "22"))
LOW_OCR_CONFIDENCE_THRESHOLD = float(os.getenv("LOW_OCR_CONFIDENCE_THRESHOLD", "0.85"))

ROOT_DIR = ROOT
DATA_DIR = ROOT / "data"
STORAGE_DIR = ROOT / "storage"
HISTORICAL_CSV = DATA_DIR / "smart_receipt_auditor_dataset_1000_rows.csv"
LEDGER_JSON = STORAGE_DIR / "expenses.json"
LEDGER_CSV = STORAGE_DIR / "expenses.csv"

for directory in (DATA_DIR, STORAGE_DIR, ROOT / "logs"):
    directory.mkdir(parents=True, exist_ok=True)
