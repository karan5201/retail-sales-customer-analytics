"""Exports static PNG chart previews for the README (matplotlib, no browser deps)."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
plt.style.use("seaborn-v0_8-whitegrid")

sales = pd.read_csv("data/fact_sales_clean.csv", parse_dates=["InvoiceDate"])
rfm = pd.read_csv("data/rfm_segments.csv")
pos = sales[sales["Quantity"] > 0].copy()
pos["Month"] = pos["InvoiceDate"].dt.to_period("M").astype(str)

monthly = pos.groupby("Month")["LineRevenue"].sum()
fig, ax = plt.subplots(figsize=(10, 4.5))
monthly.plot(ax=ax, marker="o", color="#2E5EAA")
ax.set_title("Monthly Revenue Trend (Synthetic Data)")
ax.set_ylabel("Revenue (€)")
ax.set_xlabel("")
plt.xticks(rotation=60, fontsize=7)
plt.tight_layout()
plt.savefig("assets/revenue_trend.png", dpi=150)
plt.close()

seg_counts = rfm["Segment"].value_counts()
fig, ax = plt.subplots(figsize=(10, 4.5))
seg_counts.plot(kind="bar", ax=ax, color="#2E5EAA")
ax.set_title("Customer Segments (RFM)")
ax.set_ylabel("Customers")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig("assets/rfm_segments.png", dpi=150)
plt.close()

print("exported previews")
