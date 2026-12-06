import re
import pandas as pd
from src.sentiment import analyze_sentiment

def mask_email(email):
    if not isinstance(email, str) or "@" not in email:
        return "masked"
    local, domain = email.split("@", 1)
    return f"{local[:1]}***@{domain}"

def transform_sources(pos, crm, reviews):
    pos = pos.copy()
    reviews = reviews.copy()
    customers = pd.DataFrame(crm["customers"]).copy()
    products = pd.DataFrame(crm["products"]).copy()
    stores = pd.DataFrame(crm["stores"]).copy()

    # Normalize types before validation and loading.
    pos["quantity"] = pd.to_numeric(pos["quantity"], errors="coerce")
    pos["unit_price"] = pd.to_numeric(pos["unit_price"], errors="coerce")
    pos["total_amount"] = pd.to_numeric(pos["total_amount"], errors="coerce")
    pos["transaction_timestamp"] = pd.to_datetime(pos["transaction_timestamp"], errors="coerce")
    reviews["rating_stars"] = pd.to_numeric(reviews["rating_stars"], errors="coerce")
    reviews["review_timestamp"] = pd.to_datetime(reviews["review_timestamp"], errors="coerce")

    # Remove exact duplicate transaction IDs; preserve first record.
    pos = pos.drop_duplicates(subset=["transaction_id"], keep="first")
    # Quarantine invalid critical records by excluding them from curated fact data.
    pos = pos.dropna(subset=[
        "transaction_id", "store_id", "product_id", "quantity",
        "unit_price", "transaction_timestamp"
    ])
    pos = pos[(pos["quantity"] > 0) & (pos["unit_price"] > 0)]
    # Proposal timeliness rule: do not load transactions dated in the future.
    pos = pos[pos["transaction_timestamp"] <= pd.Timestamp.now()]
    pos["customer_id"] = pos["customer_id"].fillna("CUST-GUEST")
    pos["total_amount"] = pos["quantity"] * pos["unit_price"]

    customers["email_masked"] = customers["email"].apply(mask_email)
    customers = customers.drop(columns=["email"], errors="ignore")

    sentiment = reviews["review_text"].apply(analyze_sentiment)
    reviews["sentiment_score"] = sentiment.apply(lambda x: x[0])
    reviews["sentiment_label"] = sentiment.apply(lambda x: x[1])
    reviews = reviews.dropna(subset=["review_id", "customer_id", "product_id", "review_timestamp"])
    reviews = reviews.drop_duplicates(subset=["review_id"], keep="first")
    reviews = reviews[reviews["rating_stars"].between(1, 5)]

    valid_customers = set(customers["customer_id"])
    valid_products = set(products["product_id"])
    valid_stores = set(stores["store_id"])
    pos = pos[
        pos["customer_id"].isin(valid_customers | {"CUST-GUEST"}) &
        pos["product_id"].isin(valid_products) &
        pos["store_id"].isin(valid_stores)
    ]
    reviews = reviews[
        reviews["customer_id"].isin(valid_customers) &
        reviews["product_id"].isin(valid_products)
    ]

    if "CUST-GUEST" in set(pos["customer_id"]):
        guest = pd.DataFrame([{
            "customer_id": "CUST-GUEST",
            "customer_name": "Pelanggan Tamu",
            "city": "Unknown",
            "membership_tier": "Guest",
            "email_masked": "g***@guest.invalid"
        }])
        customers = pd.concat([customers, guest], ignore_index=True)

    # Aggregate review sentiment by customer/product for sales fact enrichment.
    sentiment_agg = reviews.groupby(["customer_id", "product_id"], as_index=False).agg(
        sentiment_score=("sentiment_score", "mean")
    )
    pos = pos.merge(sentiment_agg, on=["customer_id", "product_id"], how="left")
    pos["sentiment_score"] = pos["sentiment_score"].fillna(0.0)
    pos["transaction_date"] = pos["transaction_timestamp"].dt.date
    return pos, customers, products, stores, reviews
