"""
RFM segmentation + monthly cohort retention.

RFM: Recency (days since last order), Frequency (# orders), Monetary (total spend).
Each is scored 1-5 by quintile, combined into a segment label using a
standard RFM rulebook (Champions, Loyal, At Risk, New, Hibernating, Lost).

Cohort analysis: group customers by signup month, track what % of each
cohort is still purchasing in each subsequent month (classic retention
matrix used in every subscription/retail BI review).
"""
import pandas as pd
import numpy as np
import os

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

sales = pd.read_csv("data/fact_sales_clean.csv", parse_dates=["InvoiceDate"])
customers = pd.read_csv("data/dim_customers.csv", parse_dates=["SignupDate"])

pos = sales[(sales["Quantity"] > 0) & (sales["CustomerID"] != "GUEST")].copy()

ref_date = pos["InvoiceDate"].max() + pd.Timedelta(days=1)

rfm = pos.groupby("CustomerID").agg(
    recency_days=("InvoiceDate", lambda x: (ref_date - x.max()).days),
    frequency=("InvoiceNo", "nunique"),
    monetary=("LineRevenue", "sum"),
).reset_index()

def score_quintile(series, ascending):
    ranks = series.rank(method="first", ascending=ascending)
    return pd.qcut(ranks, 5, labels=[1, 2, 3, 4, 5]).astype(int)

rfm["R"] = score_quintile(rfm["recency_days"], ascending=False)  # low recency days = high score
rfm["F"] = score_quintile(rfm["frequency"], ascending=True)
rfm["M"] = score_quintile(rfm["monetary"], ascending=True)
rfm["RFM_Score"] = rfm["R"].astype(str) + rfm["F"].astype(str) + rfm["M"].astype(str)

def segment(row):
    r, f, m = row["R"], row["F"], row["M"]
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r >= 3 and f >= 3:
        return "Loyal Customers"
    if r >= 4 and f <= 2:
        return "New Customers"
    if r <= 2 and f >= 4:
        return "At Risk"
    if r <= 2 and f <= 2 and m <= 2:
        return "Lost"
    if r == 3:
        return "Needs Attention"
    return "Hibernating"

rfm["Segment"] = rfm.apply(segment, axis=1)
rfm = rfm.merge(customers[["CustomerID", "Country"]], on="CustomerID", how="left")
rfm.to_csv("data/rfm_segments.csv", index=False)

print("RFM segment distribution:")
print(rfm["Segment"].value_counts())

# ---- Cohort retention ----
cust_month = customers.set_index("CustomerID")["SignupDate"].dt.to_period("M")
pos["OrderMonth"] = pos["InvoiceDate"].dt.to_period("M")
pos["CohortMonth"] = pos["CustomerID"].map(cust_month)

pos["CohortIndex"] = (
    (pos["OrderMonth"].dt.year - pos["CohortMonth"].dt.year) * 12
    + (pos["OrderMonth"].dt.month - pos["CohortMonth"].dt.month)
)

cohort_data = pos.groupby(["CohortMonth", "CohortIndex"])["CustomerID"].nunique().reset_index()
cohort_pivot = cohort_data.pivot(index="CohortMonth", columns="CohortIndex", values="CustomerID")
cohort_size = cohort_pivot.iloc[:, 0]
retention = cohort_pivot.divide(cohort_size, axis=0).round(3)
retention.to_csv("data/cohort_retention.csv")

print("\nCohort retention matrix shape:", retention.shape)
