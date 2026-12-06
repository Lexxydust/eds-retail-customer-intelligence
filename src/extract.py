import json
import pandas as pd
from src.config import SOURCE_FILES

REQUIRED_POS = {
    "transaction_id", "store_id", "customer_id", "product_id",
    "quantity", "unit_price", "total_amount", "transaction_timestamp"
}
REQUIRED_REVIEW = {
    "review_id", "customer_id", "product_id", "review_text",
    "rating_stars", "review_timestamp"
}

def extract_sources():
    for key, path in SOURCE_FILES.items():
        if not path.exists():
            raise FileNotFoundError(f"Sumber data '{key}' tidak ditemukan: {path}")

    pos = pd.read_csv(SOURCE_FILES["pos"])
    crm = json.loads(SOURCE_FILES["crm"].read_text(encoding="utf-8"))
    reviews = pd.read_csv(SOURCE_FILES["reviews"])

    missing_pos = REQUIRED_POS - set(pos.columns)
    missing_reviews = REQUIRED_REVIEW - set(reviews.columns)
    if missing_pos:
        raise ValueError(f"Kolom POS tidak lengkap: {sorted(missing_pos)}")
    if missing_reviews:
        raise ValueError(f"Kolom review tidak lengkap: {sorted(missing_reviews)}")
    for key in ("customers", "products", "stores"):
        if key not in crm or not isinstance(crm[key], list):
            raise ValueError(f"Struktur CRM JSON tidak valid: '{key}' harus berupa list")

    return pos, crm, reviews
