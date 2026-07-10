import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os

st.set_page_config(page_title="Retail Sales & Customer Analytics", layout="wide", page_icon="🛍️")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

@st.cache_data
def load_data():
    sales = pd.read_csv(os.path.join(BASE, "data/fact_sales_clean.csv"), parse_dates=["InvoiceDate"])
    rfm = pd.read_csv(os.path.join(BASE, "data/rfm_segments.csv"))
    retention = pd.read_csv(os.path.join(BASE, "data/cohort_retention.csv"), index_col=0)
    dq = pd.read_json(os.path.join(BASE, "data/data_quality_report.json"), typ="series")
    return sales, rfm, retention, dq

sales, rfm, retention, dq = load_data()
pos = sales[sales["Quantity"] > 0].copy()
pos["Month"] = pos["InvoiceDate"].dt.to_period("M").astype(str)

st.title("🛍️ Retail Sales & Customer Analytics")
st.caption("Synthetic dataset · 26 months of transactions · SQL data mart + Python (RFM/cohorts) + Streamlit")

with st.sidebar:
    st.header("Filters")
    categories = st.multiselect("Category", sorted(pos["Category"].dropna().unique()), default=None)
    channels = st.multiselect("Channel", sorted(pos["Channel"].unique()), default=None)
    countries = st.multiselect("Country", sorted(pos["Country"].unique()), default=None)
    st.divider()
    with st.expander("Data quality report"):
        st.json(dq.to_dict())

f = pos.copy()
if categories:
    f = f[f["Category"].isin(categories)]
if channels:
    f = f[f["Channel"].isin(channels)]
if countries:
    f = f[f["Country"].isin(countries)]

# ---- KPI row ----
total_revenue = f["LineRevenue"].sum()
total_orders = f["InvoiceNo"].nunique()
aov = total_revenue / total_orders if total_orders else 0
active_customers = f.loc[f["CustomerID"] != "GUEST", "CustomerID"].nunique()
return_rate = (sales[sales["Quantity"] < 0]["InvoiceNo"].nunique() / sales["InvoiceNo"].nunique()) * 100

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue", f"€{total_revenue:,.0f}")
k2.metric("Orders", f"{total_orders:,}")
k3.metric("Avg Order Value", f"€{aov:,.2f}")
k4.metric("Active Customers", f"{active_customers:,}")
k5.metric("Return Rate", f"{return_rate:.1f}%")

st.divider()

col1, col2 = st.columns([2, 1])
with col1:
    monthly = f.groupby("Month").agg(Revenue=("LineRevenue", "sum"), Orders=("InvoiceNo", "nunique")).reset_index()
    fig = px.line(monthly, x="Month", y="Revenue", markers=True, title="Monthly Revenue Trend")
    st.plotly_chart(fig, use_container_width=True)
with col2:
    cat_rev = f.groupby("Category")["LineRevenue"].sum().sort_values(ascending=False).reset_index()
    fig2 = px.bar(cat_rev, x="LineRevenue", y="Category", orientation="h", title="Revenue by Category")
    st.plotly_chart(fig2, use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    seg_counts = rfm["Segment"].value_counts().reset_index()
    seg_counts.columns = ["Segment", "Customers"]
    fig3 = px.bar(seg_counts, x="Segment", y="Customers", color="Segment", title="Customer Segments (RFM)")
    st.plotly_chart(fig3, use_container_width=True)
with col4:
    seg_rev = rfm.groupby("Segment")["monetary"].sum().sort_values(ascending=False).reset_index()
    fig4 = px.pie(seg_rev, names="Segment", values="monetary", title="Revenue Share by Segment", hole=0.4)
    st.plotly_chart(fig4, use_container_width=True)

st.divider()
st.subheader("Monthly Cohort Retention")
st.caption("Row = signup month cohort. Column = months since signup. Value = % of cohort still purchasing.")
fig5 = px.imshow(retention.iloc[:15, :12], text_auto=".0%", color_continuous_scale="Blues", aspect="auto")
st.plotly_chart(fig5, use_container_width=True)

st.divider()
st.subheader("Top 10 Products by Revenue")
top_products = f.groupby("ProductName")["LineRevenue"].sum().sort_values(ascending=False).head(10).reset_index()
st.dataframe(top_products, use_container_width=True, hide_index=True)

st.caption("Data is synthetic, generated for portfolio purposes. See /data/generate_data.py for generation logic.")
