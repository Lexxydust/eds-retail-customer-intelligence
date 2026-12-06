from pathlib import Path
import os
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")

DATA_DIR = ROOT_DIR / "data" / "raw"
REPORT_DIR = ROOT_DIR / "reports"
SQL_DIR = ROOT_DIR / "sql"

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "eds_retail"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
}

RETENTION_YEARS = int(os.getenv("RETENTION_YEARS", "5"))

SOURCE_FILES = {
    "pos": DATA_DIR / "pos_transactions.csv",
    "crm": DATA_DIR / "master_crm.json",
    "reviews": DATA_DIR / "customer_reviews.csv",
}

def validate_config():
    if not DB_CONFIG["password"]:
        raise ValueError("DB_PASSWORD belum diisi. Salin .env.example menjadi .env lalu isi kredensial PostgreSQL.")
