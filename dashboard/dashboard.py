import pandas as pd
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st
import plotly.express as px
from src.metadata import DATA_DICTIONARY
from src.governance import ROLES
from src.db import get_connection
from src.governance import verify_password, can_access
from dashboard.queries import sales_data, reviews_data, quality_data, lineage_data

st.set_page_config(page_title="Enterprise Retail Intelligence", page_icon="📊", layout="wide")

def authenticate(username, password):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT username,role,password_hash FROM app_users WHERE username=%s AND is_active=TRUE", (username,))
            row = cur.fetchone()
        if row and verify_password(password, row[2]):
            return {"username": row[0], "role": row[1]}
        return None
    finally:
        conn.close()

if "user" not in st.session_state:
    st.title("Enterprise Retail & Customer Intelligence")
    st.subheader("Login")
    with st.form("login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
    if submitted:
        user = authenticate(username, password)
        if user:
            st.session_state.user = user
            st.rerun()
        else:
            st.error("Username atau password salah.")
    st.info("Akun demo awal: admin / AdminDemo!2026, analyst / AnalystDemo!2026, executive / ExecutiveDemo!2026. Ganti password melalui .env dan bootstrap ulang pada lingkungan baru.")
    st.stop()

user = st.session_state.user
role = user["role"]
with st.sidebar:
    st.write(f"Login: **{user['username']}**")
    st.write(f"Role: **{role.upper()}**")
    if st.button("Logout"):
        del st.session_state.user
        st.rerun()
    st.caption("Gunakan tombol refresh browser atau Rerun untuk mengambil data terbaru.")

st.title("Enterprise Retail & Customer Intelligence Platform")
st.caption("Hybrid data integration | PostgreSQL Data Warehouse | Sales & Customer Sentiment")

if not can_access(role, "dashboard"):
    st.error("Role tidak memiliki akses dashboard.")
    st.stop()

sales = sales_data()
if sales.empty:
    st.warning("Belum ada data. Jalankan `python -m src.pipeline` terlebih dahulu.")
    st.stop()

min_date = sales["full_date"].min()
max_date = sales["full_date"].max()
with st.sidebar:
    st.subheader("Filter")
    date_range = st.date_input("Rentang tanggal", value=(min_date, max_date))
    categories = sorted(sales["category"].dropna().unique().tolist())
    selected_categories = st.multiselect("Kategori", categories, default=categories)
    regions = sorted(sales["region"].dropna().unique().tolist())
    selected_regions = st.multiselect("Wilayah", regions, default=regions)

filtered = sales.copy()
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    filtered = filtered[
    (filtered["full_date"] >= date_range[0]) &
    (filtered["full_date"] <= date_range[1])
]
if selected_categories:
    filtered = filtered[filtered["category"].isin(selected_categories)]
if selected_regions:
    filtered = filtered[filtered["region"].isin(selected_regions)]

revenue = filtered["total_amount"].sum()
transactions = filtered["transaction_id"].nunique()
aov = filtered.groupby("transaction_id")["total_amount"].sum().mean() if transactions else 0
profit = filtered["estimated_profit"].sum()

c1,c2,c3,c4 = st.columns(4)
c1.metric("Total Revenue", f"Rp {revenue:,.0f}")
c2.metric("Transactions", f"{transactions:,}")
c3.metric("Average Order Value", f"Rp {aov:,.0f}")
c4.metric("Estimated Profit", f"Rp {profit:,.0f}")

if can_access(role, "sales"):
    left,right = st.columns(2)
    with left:
        st.subheader("Revenue by Category")
        cat = filtered.groupby("category", as_index=False)["total_amount"].sum().sort_values("total_amount", ascending=False)
        st.plotly_chart(px.bar(cat, x="category", y="total_amount", text_auto=".2s"), use_container_width=True)
    with right:
        st.subheader("Revenue Trend")
        trend = filtered.groupby("full_date", as_index=False)["total_amount"].sum()
        st.plotly_chart(px.line(trend, x="full_date", y="total_amount", markers=True), use_container_width=True)

    st.subheader("Regional Performance")
    reg = filtered.groupby("region", as_index=False).agg(revenue=("total_amount","sum"), profit=("estimated_profit","sum"))
    st.plotly_chart(px.bar(reg, x="region", y="revenue", color="region"), use_container_width=True)

    st.subheader("Top Products")
    top = filtered.groupby("product_name", as_index=False).agg(revenue=("total_amount","sum"), quantity=("quantity","sum")).sort_values("revenue", ascending=False).head(10)
    st.dataframe(top, use_container_width=True)

if can_access(role, "customers"):
    st.subheader("Customer Analytics")
    cust = filtered.groupby(["customer_name","membership_tier"], as_index=False).agg(
        total_spend=("total_amount","sum"), transactions=("transaction_id","nunique")
    ).sort_values("total_spend", ascending=False).head(15)
    st.dataframe(cust, use_container_width=True)

if can_access(role, "dashboard"):
    reviews = reviews_data()
    st.subheader("Customer Experience & Sentiment")
    if not reviews.empty:
        a,b = st.columns(2)
        with a:
            labels = reviews["sentiment_label"].value_counts().rename_axis("sentiment").reset_index(name="count")
            st.plotly_chart(px.pie(labels, names="sentiment", values="count", title="Sentiment Distribution"), use_container_width=True)
        with b:
            st.plotly_chart(px.histogram(reviews, x="rating_stars", color="sentiment_label", title="Rating and Sentiment"), use_container_width=True)
        if can_access(role, "customers"):
            st.dataframe(reviews[["review_timestamp","product_name","rating_stars","sentiment_label","sentiment_score","review_text"]], use_container_width=True)

if can_access(role, "data_quality"):
    st.subheader("Data Quality Monitoring")
    dq = quality_data()
    if not dq.empty:
        st.dataframe(dq, use_container_width=True)
        st.metric("Average DQ pass rate", f"{dq['pass_rate'].mean():.2f}%")

if role == "admin":
    st.subheader("ETL Data Lineage")
    st.dataframe(lineage_data(), use_container_width=True)
    st.subheader("Metadata Management")
    metadata_df = pd.DataFrame(
        DATA_DICTIONARY,
        columns=["Table Name", "Column Name", "Data Type", "Description"]
    )
    st.dataframe(metadata_df, use_container_width=True)
    st.subheader("Data Governance")
    governance_df = pd.DataFrame([
        {"Role": role_name, "Permissions": ", ".join(sorted(permissions))}
        for role_name, permissions in ROLES.items()
    ])
    st.dataframe(governance_df, use_container_width=True)
