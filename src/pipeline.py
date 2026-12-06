import logging
from datetime import datetime
import pandas as pd
from src.config import REPORT_DIR, validate_config
from src.db import get_connection, initialize_schema
from src.extract import extract_sources
from src.transform import transform_sources
from src.quality import quality_checks
from src.metadata import DATA_DICTIONARY, record_lineage
from src.governance import seed_demo_users

LOG = logging.getLogger("eds.etl")

def _date_id(value):
    return int(pd.Timestamp(value).strftime("%Y%m%d"))

def run_pipeline():
    validate_config()
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[logging.FileHandler(REPORT_DIR / "etl.log", encoding="utf-8"), logging.StreamHandler()]
    )
    LOG.info("Starting EDS ETL pipeline")
    initialize_schema()

    pos_raw, crm, reviews_raw = extract_sources()
    dq = quality_checks(pos_raw, crm, reviews_raw)
    pos, customers, products, stores, reviews = transform_sources(pos_raw, crm, reviews_raw)

    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                # Full refresh inside one transaction: reruns are idempotent.
                cur.execute("TRUNCATE fact_reviews, fact_sales, dim_date, dim_customer, dim_product, dim_store RESTART IDENTITY CASCADE")

                cur.executemany(
                    """INSERT INTO dim_customer(customer_id,customer_name,email_masked,city,membership_tier)
                       VALUES (%s,%s,%s,%s,%s)""",
                    [(
                        r["customer_id"], r.get("customer_name","Unknown"), r.get("email_masked"),
                        r.get("city"), r.get("membership_tier")
                    ) for _, r in customers.iterrows()]
                )
                cur.executemany(
                    "INSERT INTO dim_product(product_id,product_name,category,unit_cost) VALUES (%s,%s,%s,%s)",
                    [(
                        r["product_id"], r.get("product_name","Unknown"), r.get("category"),
                        float(r.get("unit_cost",0) or 0)
                    ) for _, r in products.iterrows()]
                )
                cur.executemany(
                    "INSERT INTO dim_store(store_id,store_name,city,region) VALUES (%s,%s,%s,%s)",
                    [(
                        r["store_id"], r.get("store_name","Unknown"), r.get("city"), r.get("region")
                    ) for _, r in stores.iterrows()]
                )

                date_values = sorted(set(pos["transaction_date"].tolist()))
                date_rows = []
                for d in date_values:
                    ts = pd.Timestamp(d)
                    date_rows.append((_date_id(ts), ts.date(), ts.day_name(), ts.month, ts.quarter, ts.year))
                cur.executemany(
                    """INSERT INTO dim_date(date_id,full_date,day_of_week,month,quarter,year)
                       VALUES (%s,%s,%s,%s,%s,%s)""", date_rows
                )

                sales_rows = []
                for _, r in pos.iterrows():
                    sales_rows.append((
                        str(r["transaction_id"]), _date_id(r["transaction_date"]),
                        str(r["customer_id"]), str(r["product_id"]), str(r["store_id"]),
                        int(r["quantity"]), float(r["unit_price"]), float(r["total_amount"]),
                        float(r["sentiment_score"])
                    ))
                cur.executemany(
                    """INSERT INTO fact_sales(transaction_id,date_id,customer_id,product_id,store_id,
                       quantity,unit_price,total_amount,sentiment_score)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""", sales_rows
                )

                review_rows = [(
                    str(r["review_id"]), str(r["customer_id"]), str(r["product_id"]),
                    str(r["review_text"]), int(r["rating_stars"]), r["review_timestamp"].to_pydatetime(),
                    float(r["sentiment_score"]), str(r["sentiment_label"])
                ) for _, r in reviews.iterrows()]
                cur.executemany(
                    """INSERT INTO fact_reviews(review_id,customer_id,product_id,review_text,
                       rating_stars,review_timestamp,sentiment_score,sentiment_label)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""", review_rows
                )

                cur.execute("DELETE FROM dq_results")
                cur.executemany(
                    """INSERT INTO dq_results(check_name,total_rows,failed_rows,pass_rate,status)
                       VALUES (%s,%s,%s,%s,%s)""",
                    [(
                        r.check_name, int(r.total_rows), int(r.failed_rows),
                        float(r.pass_rate), r.status
                    ) for r in dq.itertuples()]
                )

                cur.execute("DELETE FROM data_dictionary")
                cur.executemany(
                    "INSERT INTO data_dictionary(table_name,column_name,data_type,description) VALUES (%s,%s,%s,%s)",
                    DATA_DICTIONARY
                )
                seed_demo_users(cur)
                record_lineage(cur, "pos_transactions.csv", "fact_sales", len(pos), "SUCCESS", "POS cleaned and loaded")
                record_lineage(cur, "master_crm.json", "dim_customer/dim_product/dim_store", len(customers)+len(products)+len(stores), "SUCCESS", "CRM master dimensions loaded")
                record_lineage(cur, "customer_reviews.csv", "fact_reviews/fact_sales", len(reviews), "SUCCESS", "Lexicon sentiment analysis applied")

        dq.to_csv(REPORT_DIR / "data_quality_report.csv", index=False)
        LOG.info("ETL completed: %s sales, %s reviews", len(pos), len(reviews))
        return {"sales": len(pos), "reviews": len(reviews), "dq_checks": len(dq), "dq": dq}
    except Exception:
        conn.rollback()
        LOG.exception("ETL failed; transaction rolled back")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    result = run_pipeline()
    print(f"ETL SUCCESS | sales={result['sales']} | reviews={result['reviews']} | checks={result['dq_checks']}")
