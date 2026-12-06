import os
import pytest
from src.config import DB_CONFIG

@pytest.fixture(scope="session")
def db_available():
    try:
        import psycopg2
        conn = psycopg2.connect(**DB_CONFIG)
        conn.close()
        return True
    except Exception:
        pytest.skip("PostgreSQL belum tersedia; jalankan PostgreSQL dan konfigurasi .env.")
