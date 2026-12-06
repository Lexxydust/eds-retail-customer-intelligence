from src.config import RETENTION_YEARS
from src.db import get_connection

def archive_old_sales():
    """Move sales older than retention window to archive, then remove active rows."""
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS fact_sales_archive
                    (LIKE fact_sales INCLUDING DEFAULTS INCLUDING CONSTRAINTS INCLUDING INDEXES)
                """)
                cur.execute("""
                    INSERT INTO fact_sales_archive
                    SELECT f.* FROM fact_sales f
                    JOIN dim_date d ON d.date_id=f.date_id
                    WHERE d.full_date < CURRENT_DATE - (%s * INTERVAL '1 year')
                    ON CONFLICT (transaction_id) DO NOTHING
                """, (RETENTION_YEARS,))
                archived = cur.rowcount
                cur.execute("""
                    DELETE FROM fact_sales f USING dim_date d
                    WHERE f.date_id=d.date_id
                      AND d.full_date < CURRENT_DATE - (%s * INTERVAL '1 year')
                """, (RETENTION_YEARS,))
        return archived
    finally:
        conn.close()

if __name__ == "__main__":
    print(f"Archived rows: {archive_old_sales()}")
