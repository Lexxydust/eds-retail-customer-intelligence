import pandas as pd

def quality_checks(pos, crm, reviews):
    """Return measured checks: check_name, total_rows, failed_rows, pass_rate, status."""
    checks = []

    def add(name, total, failed):
        total = int(total)
        failed = int(failed)
        rate = 100.0 if total == 0 else round((total - failed) / total * 100, 2)
        checks.append({
            "check_name": name, "total_rows": total, "failed_rows": failed,
            "pass_rate": rate, "status": "PASS" if failed == 0 else "WARNING"
        })

    add("Completeness - transaction_id", len(pos), pos["transaction_id"].isna().sum())
    add("Completeness - product_id", len(pos), pos["product_id"].isna().sum())
    add("Completeness - customer_id", len(pos), pos["customer_id"].isna().sum())
    add("Uniqueness - transaction_id", len(pos), pos["transaction_id"].duplicated().sum())
    qty = pd.to_numeric(pos["quantity"], errors="coerce")
    price = pd.to_numeric(pos["unit_price"], errors="coerce")
    add("Validity - quantity > 0", len(pos), (qty.isna() | (qty <= 0)).sum())
    add("Validity - unit_price > 0", len(pos), (price.isna() | (price <= 0)).sum())

    expected = qty * price
    actual = pd.to_numeric(pos["total_amount"], errors="coerce")
    add("Accuracy - total_amount", len(pos), (actual.isna() | ((actual - expected).abs() > 0.01)).sum())

    timestamps = pd.to_datetime(pos["transaction_timestamp"], errors="coerce")
    future_timestamps = timestamps.notna() & (timestamps > pd.Timestamp.now())
    add("Timeliness - timestamp valid and not future", len(pos), timestamps.isna().sum() + future_timestamps.sum())

    customer_ids = {x.get("customer_id") for x in crm["customers"]}
    product_ids = {x.get("product_id") for x in crm["products"]}
    store_ids = {x.get("store_id") for x in crm["stores"]}
    invalid_refs = (
        (~pos["customer_id"].isin(customer_ids)) |
        (~pos["product_id"].isin(product_ids)) |
        (~pos["store_id"].isin(store_ids))
    )
    add("Consistency - POS master references", len(pos), invalid_refs.sum())

    review_refs = (~reviews["customer_id"].isin(customer_ids)) | (~reviews["product_id"].isin(product_ids))
    add("Consistency - review master references", len(reviews), review_refs.sum())

    add("Validity - review rating 1..5", len(reviews),
        (~pd.to_numeric(reviews["rating_stars"], errors="coerce").between(1, 5)).sum())
    return pd.DataFrame(checks)
