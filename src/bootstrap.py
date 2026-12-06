from src.config import validate_config
from src.db import initialize_schema, get_connection
from src.governance import seed_demo_users
from src.metadata import DATA_DICTIONARY

def main():
    validate_config()
    initialize_schema()
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                seed_demo_users(cur)
                cur.executemany(
                    """INSERT INTO data_dictionary(table_name,column_name,data_type,description)
                       VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING""",
                    DATA_DICTIONARY
                )
    finally:
        conn.close()
    print("Database schema and demo application users are ready.")

if __name__ == "__main__":
    main()
