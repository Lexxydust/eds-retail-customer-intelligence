import psycopg2
from psycopg2.extras import execute_values
from contextlib import contextmanager
from src.config import DB_CONFIG, SQL_DIR

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

@contextmanager
def connection():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def initialize_schema():
    sql = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)

def insert_many(cur, sql, rows):
    if rows:
        execute_values(cur, sql, rows, page_size=1000)
