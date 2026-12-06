import pandas as pd
from src.db import get_connection

def read_df(query, params=None):
    conn = get_connection()
    try:
        return pd.read_sql_query(query, conn, params=params)
    finally:
        conn.close()

def sales_data():
    return read_df("""
        SELECT f.transaction_id, d.full_date, c.customer_name, c.city AS customer_city,
               c.membership_tier, p.product_name, p.category, p.unit_cost,
               s.store_name, s.region, f.quantity, f.unit_price, f.total_amount,
               (f.total_amount - (p.unit_cost*f.quantity)) AS estimated_profit,
               f.sentiment_score
        FROM fact_sales f
        JOIN dim_date d ON d.date_id=f.date_id
        JOIN dim_customer c ON c.customer_id=f.customer_id
        JOIN dim_product p ON p.product_id=f.product_id
        JOIN dim_store s ON s.store_id=f.store_id
    """)

def reviews_data():
    return read_df("""
        SELECT r.review_id, r.review_timestamp, p.product_name, p.category,
               c.customer_name, r.rating_stars, r.sentiment_score, r.sentiment_label,
               r.review_text
        FROM fact_reviews r
        JOIN dim_product p ON p.product_id=r.product_id
        JOIN dim_customer c ON c.customer_id=r.customer_id
    """)

def quality_data():
    return read_df("SELECT check_name,total_rows,failed_rows,pass_rate,status,checked_at FROM dq_results ORDER BY dq_id")

def lineage_data():
    return read_df("SELECT source_name,target_name,rows_processed,status,details,executed_at FROM etl_lineage ORDER BY lineage_id DESC")
