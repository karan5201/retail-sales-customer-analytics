-- Example analytical SQL used to validate the Python pipeline / for BI tool hookup.

-- 1. Monthly revenue trend
SELECT strftime('%Y-%m', invoice_date) AS month,
       SUM(line_revenue) AS revenue,
       COUNT(DISTINCT invoice_no) AS orders,
       ROUND(SUM(line_revenue) * 1.0 / COUNT(DISTINCT invoice_no), 2) AS aov
FROM fact_sales
WHERE quantity > 0
GROUP BY 1
ORDER BY 1;

-- 2. Top 10 products by revenue
SELECT p.product_name, p.category, SUM(f.line_revenue) AS revenue
FROM fact_sales f
JOIN dim_products p ON f.product_id = p.product_id
WHERE f.quantity > 0
GROUP BY 1, 2
ORDER BY revenue DESC
LIMIT 10;

-- 3. RFM base query (recency/frequency/monetary per customer)
WITH ref_date AS (SELECT MAX(invoice_date) AS max_date FROM fact_sales)
SELECT
    c.customer_id,
    CAST(julianday((SELECT max_date FROM ref_date)) - julianday(MAX(f.invoice_date)) AS INT) AS recency_days,
    COUNT(DISTINCT f.invoice_no) AS frequency,
    ROUND(SUM(f.line_revenue), 2) AS monetary
FROM fact_sales f
JOIN dim_customers c ON f.customer_id = c.customer_id
WHERE f.quantity > 0
GROUP BY c.customer_id;

-- 4. Revenue by country and channel
SELECT c.country, f.channel, SUM(f.line_revenue) AS revenue
FROM fact_sales f
JOIN dim_customers c ON f.customer_id = c.customer_id
WHERE f.quantity > 0
GROUP BY 1, 2
ORDER BY 1, 2;
