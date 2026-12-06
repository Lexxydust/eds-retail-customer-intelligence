CREATE TABLE IF NOT EXISTS dim_customer (
    customer_id TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    email_masked TEXT,
    city TEXT,
    membership_tier TEXT
);

CREATE TABLE IF NOT EXISTS dim_product (
    product_id TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT,
    unit_cost NUMERIC(18,2) NOT NULL DEFAULT 0 CHECK (unit_cost >= 0)
);

CREATE TABLE IF NOT EXISTS dim_store (
    store_id TEXT PRIMARY KEY,
    store_name TEXT NOT NULL,
    city TEXT,
    region TEXT
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_id INTEGER PRIMARY KEY,
    full_date DATE UNIQUE NOT NULL,
    day_of_week TEXT,
    month INTEGER CHECK (month BETWEEN 1 AND 12),
    quarter INTEGER CHECK (quarter BETWEEN 1 AND 4),
    year INTEGER
);

CREATE TABLE IF NOT EXISTS fact_sales (
    sales_id BIGSERIAL PRIMARY KEY,
    transaction_id TEXT NOT NULL UNIQUE,
    date_id INTEGER NOT NULL REFERENCES dim_date(date_id),
    customer_id TEXT NOT NULL REFERENCES dim_customer(customer_id),
    product_id TEXT NOT NULL REFERENCES dim_product(product_id),
    store_id TEXT NOT NULL REFERENCES dim_store(store_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(18,2) NOT NULL CHECK (unit_price > 0),
    total_amount NUMERIC(18,2) NOT NULL CHECK (total_amount >= 0),
    sentiment_score NUMERIC(5,3) NOT NULL DEFAULT 0 CHECK (sentiment_score BETWEEN -1 AND 1)
);

-- Detail table preserves review-level sentiment for analysis and traceability.
CREATE TABLE IF NOT EXISTS fact_reviews (
    review_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL REFERENCES dim_customer(customer_id),
    product_id TEXT NOT NULL REFERENCES dim_product(product_id),
    review_text TEXT NOT NULL,
    rating_stars INTEGER NOT NULL CHECK (rating_stars BETWEEN 1 AND 5),
    review_timestamp TIMESTAMP NOT NULL,
    sentiment_score NUMERIC(5,3) NOT NULL CHECK (sentiment_score BETWEEN -1 AND 1),
    sentiment_label TEXT NOT NULL CHECK (sentiment_label IN ('positive','negative','neutral'))
);

CREATE TABLE IF NOT EXISTS dq_results (
    dq_id BIGSERIAL PRIMARY KEY,
    check_name TEXT NOT NULL,
    total_rows INTEGER NOT NULL,
    failed_rows INTEGER NOT NULL,
    pass_rate NUMERIC(5,2) NOT NULL,
    status TEXT NOT NULL,
    checked_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS etl_lineage (
    lineage_id BIGSERIAL PRIMARY KEY,
    source_name TEXT NOT NULL,
    target_name TEXT NOT NULL,
    rows_processed INTEGER NOT NULL,
    status TEXT NOT NULL,
    details TEXT,
    executed_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS data_dictionary (
    table_name TEXT NOT NULL,
    column_name TEXT NOT NULL,
    data_type TEXT NOT NULL,
    description TEXT NOT NULL,
    PRIMARY KEY (table_name, column_name)
);

CREATE TABLE IF NOT EXISTS app_users (
    user_id BIGSERIAL PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin','analyst','executive')),
    password_hash TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE INDEX IF NOT EXISTS idx_fact_sales_date ON fact_sales(date_id);
CREATE INDEX IF NOT EXISTS idx_fact_sales_product ON fact_sales(product_id);
CREATE INDEX IF NOT EXISTS idx_fact_sales_customer ON fact_sales(customer_id);
CREATE INDEX IF NOT EXISTS idx_fact_reviews_date ON fact_reviews(review_timestamp);
CREATE INDEX IF NOT EXISTS idx_fact_reviews_product ON fact_reviews(product_id);

-- RBAC database roles can be provisioned by a PostgreSQL administrator separately.
-- See sql/postgres_roles.sql. Application RBAC is also enforced in the dashboard.
