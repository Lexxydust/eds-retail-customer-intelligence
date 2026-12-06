from src.db import get_connection, initialize_schema

def test_database_schema_and_tables(db_available):
    initialize_schema()
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
            names = {r[0] for r in cur.fetchall()}
        required = {"fact_sales","dim_customer","dim_product","dim_store","dim_date","fact_reviews","dq_results","etl_lineage","app_users"}
        assert required.issubset(names)
    finally:
        conn.close()
