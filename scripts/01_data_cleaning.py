"""
Data cleaning step.

Documents every decision made on the raw export, the way you'd explain it
in a portfolio review:
  1. Drop exact duplicate rows (system double-submitted ~1% of invoices).
  2. Rows with missing CustomerID are kept but flagged as 'GUEST' — we
     don't want to silently drop revenue, just can't attribute it to a
     known customer for RFM/cohort analysis.
  3. Rows with missing Category are backfilled from dim_products via
     ProductID (the join key is reliable even when the denormalized
     Category column wasn't populated correctly).
  4. Obvious price typos (unit price >= 5x the product's catalog price)
     are corrected back to the catalog price rather than dropped.
  5. Returns (negative Quantity) are kept as their own signal (used for
     return-rate KPI) but excluded from revenue-positive aggregates.
Outputs a clean fact table + a short data-quality report (in JSON) so the
before/after is auditable.
"""
import pandas as pd
import numpy as np
import json
import os

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

raw = pd.read_csv("data/retail_transactions_raw.csv", parse_dates=["InvoiceDate"])
products = pd.read_csv("data/dim_products.csv")

report = {"rows_raw": len(raw)}

# 1. Duplicates
before = len(raw)
raw = raw.drop_duplicates()
report["duplicates_removed"] = before - len(raw)

# 2. Missing CustomerID -> GUEST
report["missing_customer_id"] = int(raw["CustomerID"].isna().sum())
raw["CustomerID"] = raw["CustomerID"].fillna("GUEST")

# 3. Backfill missing Category from dim_products
cat_lookup = products.set_index("ProductID")["Category"].to_dict()
missing_cat_mask = raw["Category"].isna()
report["missing_category_backfilled"] = int(missing_cat_mask.sum())
raw.loc[missing_cat_mask, "Category"] = raw.loc[missing_cat_mask, "ProductID"].map(cat_lookup)

# 4. Fix price typos (>=5x catalog price)
price_lookup = products.set_index("ProductID")["UnitPrice"].to_dict()
catalog_price = raw["ProductID"].map(price_lookup)
typo_mask = raw["UnitPrice"] >= (catalog_price * 5)
report["price_typos_fixed"] = int(typo_mask.sum())
raw.loc[typo_mask, "UnitPrice"] = catalog_price[typo_mask]

# 5. Revenue column
raw["LineRevenue"] = raw["Quantity"] * raw["UnitPrice"]
report["returns_count"] = int((raw["Quantity"] < 0).sum())
report["rows_clean"] = len(raw)
report["total_revenue_gross"] = round(raw.loc[raw["Quantity"] > 0, "LineRevenue"].sum(), 2)
report["total_returns_value"] = round(raw.loc[raw["Quantity"] < 0, "LineRevenue"].sum(), 2)

raw = raw.sort_values("InvoiceDate").reset_index(drop=True)
raw.to_csv("data/fact_sales_clean.csv", index=False)

with open("data/data_quality_report.json", "w") as f:
    json.dump(report, f, indent=2, default=str)

print(json.dumps(report, indent=2, default=str))
