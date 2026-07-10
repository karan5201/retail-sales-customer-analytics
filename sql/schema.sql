-- Retail Sales & Customer Segmentation — data mart schema (SQLite/Postgres compatible)

CREATE TABLE IF NOT EXISTS dim_customers (
    customer_id     TEXT PRIMARY KEY,
    country         TEXT,
    signup_date     DATE
);

CREATE TABLE IF NOT EXISTS dim_products (
    product_id      TEXT PRIMARY KEY,
    product_name    TEXT,
    category        TEXT,
    unit_price      NUMERIC
);

CREATE TABLE IF NOT EXISTS fact_sales (
    invoice_no      TEXT,
    invoice_date    TIMESTAMP,
    customer_id     TEXT REFERENCES dim_customers(customer_id),
    product_id      TEXT REFERENCES dim_products(product_id),
    category        TEXT,
    channel         TEXT,
    quantity        INTEGER,
    unit_price      NUMERIC,
    line_revenue    NUMERIC
);

CREATE INDEX IF NOT EXISTS idx_fact_sales_date ON fact_sales(invoice_date);
CREATE INDEX IF NOT EXISTS idx_fact_sales_customer ON fact_sales(customer_id);
