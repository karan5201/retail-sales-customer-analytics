"""
Generates a realistic (synthetic) retail transactions dataset for the
Retail Sales & Customer Segmentation project.

Design notes (documented on purpose, mirrors how you'd describe data
provenance to an interviewer):
- 26 months of daily transactions (Jan 2024 - Feb 2026), seasonal spikes
  around Nov/Dec (holiday season) and back-to-school (Aug/Sep).
- ~800 customers, ~60 SKUs across 6 categories, 2 channels (Online/Store).
- Deliberately injects data-quality issues (duplicate rows, missing
  CustomerID, negative quantities for returns, a few price typos) so the
  cleaning step in scripts/01_data_cleaning.py has real problems to solve
  and document -- this is the part hiring managers actually care about.
"""
import numpy as np
import pandas as pd
from faker import Faker
import random
import os

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

rng = np.random.default_rng(42)
random.seed(42)
fake = Faker()
Faker.seed(42)

N_CUSTOMERS = 800
N_PRODUCTS = 60
START_DATE = pd.Timestamp("2024-01-01")
END_DATE = pd.Timestamp("2026-02-28")

CATEGORIES = {
    "Electronics": (40, 900),
    "Home & Kitchen": (10, 250),
    "Apparel": (8, 150),
    "Beauty & Personal Care": (5, 80),
    "Sports & Outdoors": (10, 300),
    "Toys & Games": (5, 120),
}

COUNTRIES = ["Germany", "Austria", "Netherlands", "France", "Poland", "Belgium"]
COUNTRY_WEIGHTS = [0.45, 0.12, 0.15, 0.12, 0.1, 0.06]
CHANNELS = ["Online", "Store"]

customers = pd.DataFrame({
    "CustomerID": [f"C{100000+i}" for i in range(N_CUSTOMERS)],
    "Country": rng.choice(COUNTRIES, N_CUSTOMERS, p=COUNTRY_WEIGHTS),
    "SignupDate": [
        START_DATE + pd.Timedelta(days=int(d))
        for d in rng.integers(0, (END_DATE - START_DATE).days - 30, N_CUSTOMERS)
    ],
})

products = []
pid = 1
for cat, (lo, hi) in CATEGORIES.items():
    n_in_cat = N_PRODUCTS // len(CATEGORIES)
    for _ in range(n_in_cat):
        price = round(rng.uniform(lo, hi), 2)
        products.append({
            "ProductID": f"P{pid:04d}",
            "ProductName": f"{cat.split(' ')[0]} {fake.word().capitalize()} {pid}",
            "Category": cat,
            "UnitPrice": price,
        })
        pid += 1
products = pd.DataFrame(products)

all_days = pd.date_range(START_DATE, END_DATE, freq="D")

def day_weight(d):
    w = 1.0
    if d.month in (11, 12):
        w *= 2.4 if (d.month == 12 and d.day <= 24) else 1.8
    if d.month in (8, 9):
        w *= 1.25
    if d.weekday() >= 5:
        w *= 1.3
    return w

rows = []
invoice_counter = 500000

for d in all_days:
    n_orders = int(len(customers) * 0.045 * day_weight(d))
    n_orders = min(n_orders, len(customers))
    order_customers = customers.sample(n=n_orders, replace=False)
    for _, cust in order_customers.iterrows():
        if cust["SignupDate"] > d:
            continue
        invoice_counter += 1
        invoice_no = f"INV{invoice_counter}"
        n_items = rng.choice([1, 2, 3, 4], p=[0.45, 0.3, 0.15, 0.1])
        chosen_products = products.sample(n=n_items)
        channel = rng.choice(CHANNELS, p=[0.68, 0.32])
        for _, prod in chosen_products.iterrows():
            qty = int(rng.choice([1, 1, 2, 3, 5], p=[0.5, 0.2, 0.15, 0.1, 0.05]))
            is_return = rng.random() < 0.02
            if is_return:
                qty = -abs(qty)
            price = prod["UnitPrice"]
            if rng.random() < 0.005:
                price = round(price * 10, 2)
            rows.append({
                "InvoiceNo": invoice_no,
                "InvoiceDate": d + pd.Timedelta(hours=int(rng.integers(8, 21))),
                "CustomerID": cust["CustomerID"],
                "Country": cust["Country"],
                "ProductID": prod["ProductID"],
                "ProductName": prod["ProductName"],
                "Category": prod["Category"],
                "Quantity": qty,
                "UnitPrice": price,
                "Channel": channel,
            })

df = pd.DataFrame(rows)

missing_idx = df.sample(frac=0.015, random_state=1).index
df.loc[missing_idx, "CustomerID"] = np.nan

dup_rows = df.sample(frac=0.01, random_state=2)
df = pd.concat([df, dup_rows], ignore_index=True)

blank_cat_idx = df.sample(frac=0.004, random_state=3).index
df.loc[blank_cat_idx, "Category"] = np.nan

df = df.sample(frac=1.0, random_state=7).reset_index(drop=True)

df.to_csv("data/retail_transactions_raw.csv", index=False)
customers.to_csv("data/dim_customers.csv", index=False)
products.to_csv("data/dim_products.csv", index=False)

print(f"Rows generated: {len(df):,}")
print(f"Customers: {len(customers):,} | Products: {len(products):,}")
print(f"Date range: {df['InvoiceDate'].min()} -> {df['InvoiceDate'].max()}")
