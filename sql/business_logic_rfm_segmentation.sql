-- ============================================================================
-- RFM Customer Segmentation (SQL view replacing the RFM half of
-- scripts/02_rfm_cohort_analysis.py so this stage runs without Python)
-- ============================================================================
-- Business purpose: identify which customers drive the most revenue and which
-- are at risk of churning, using Recency / Frequency / Monetary scoring.
-- Segment rulebook and thresholds match the project's original analysis
-- exactly - this is a like-for-like port, not a redesign.
-- ============================================================================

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
  -- Quintile scoring 1 (worst) to 5 (best).
-- Recency is inverted: fewer days since last order = higher score.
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

-- Segment rulebook (matches scripts/02_rfm_cohort_analysis.py exactly,
-- order matters - first matching rule wins):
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

-- ============================================================================
-- Business interpretation (for findings.md):
-- - Champions and Loyal Customers are the retention priority: cheapest
--   revenue to protect, most expensive to lose.
-- - At Risk customers were previously frequent but havent ordered
--   recently - the highest-ROI target for a win-back campaign.
-- - Lost customers are typically not worth re-targeting unless CAC is low.
-- ============================================================================
