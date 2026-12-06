from datetime import datetime, timezone

DATA_DICTIONARY = [
    ("fact_sales", "sales_id", "BIGSERIAL", "Primary key transaksi warehouse"),
    ("fact_sales", "transaction_id", "TEXT", "ID transaksi dari POS"),
    ("fact_sales", "total_amount", "NUMERIC(18,2)", "quantity dikali unit_price"),
    ("fact_sales", "sentiment_score", "NUMERIC(5,3)", "Rata-rata skor sentimen review customer/product"),
    ("dim_customer", "email_masked", "TEXT", "Email yang sudah disamarkan"),
    ("dim_product", "unit_cost", "NUMERIC(18,2)", "Biaya per unit produk"),
    ("dim_store", "region", "TEXT", "Wilayah cabang toko"),
    ("dim_date", "full_date", "DATE", "Tanggal kalender"),
]

def record_lineage(cur, source_name, target_name, rows_processed, status, details=""):
    cur.execute(
        """INSERT INTO etl_lineage(source_name, target_name, rows_processed, status, details, executed_at)
           VALUES (%s,%s,%s,%s,%s,%s)""",
        (source_name, target_name, int(rows_processed), status, details, datetime.now(timezone.utc))
    )
