-- RFM segmentation. Ports the RFM half of scripts/02_rfm_cohort_analysis.py
-- to SQL so it runs without Python. Same rules, same thresholds.

WITH customer_metrics AS (
  SELECT
  c.customer_id,
  CAST(julianday((SELECT MAX(invoice_date) FROM fact_sales)) - julianday(MAX(f.invoice_date)) AS INT) AS recency_days,
  COUNT(DISTINCT f.invoice_no) AS frequency,
  ROUND(SUM(f.line_revenue), 2) AS monetary
  FROM fact_sales f
  JOIN dim_customers c ON c.customer_id = f.customer_id
  WHERE f.quantity > 0
  GROUP BY c.customer_id
  ),

rfm_scores AS (
  -- quintile 1-5, recency inverted (fewer days = higher score)
SELECT
  customer_id,
  recency_days,
  frequency,
  monetary,
  NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
  NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
  NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
  FROM customer_metrics
  )

SELECT
customer_id,
recency_days,
frequency,
monetary,
r_score, f_score, m_score,
CASE
WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
WHEN r_score >= 4 AND f_score <= 2 THEN 'New Customers'
WHEN r_score <= 2 AND f_score >= 4 THEN 'At Risk'
WHEN r_score <= 2 AND f_score <= 2 AND m_score <= 2 THEN 'Lost'
WHEN r_score = 3 THEN 'Needs Attention'
ELSE 'Hibernating'
END AS rfm_segment
FROM rfm_scores
ORDER BY monetary DESC;

-- Champions/Loyal = protect them, cheapest revenue to keep.
-- At Risk = used to be frequent, haven't ordered in a while, best win-back target.
-- Lost = usually not worth chasing unless CAC is low.
