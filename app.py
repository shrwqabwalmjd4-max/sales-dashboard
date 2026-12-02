from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(page_title="Sales Dashboard", layout="wide")

@st.cache_data
def load_data():
    file_path = Path(__file__).parent / "data" / "sales.csv"
    return pd.read_csv(file_path)

df = load_data()
st.sidebar.title("Filters")

branches = st.sidebar.multiselect("Branch", df["Branch"].unique(), default=df["Branch"].unique())
categories = st.sidebar.multiselect("Category", df["Category"].unique(), default=df["Category"].unique())
months = st.sidebar.multiselect("Month", df["Month"].unique(), default=df["Month"].unique())

filtered = df[
    df["Branch"].isin(branches)
    & df["Category"].isin(categories)
    & df["Month"].isin(months)
]

if filtered.empty:
    st.warning("No data matches the selected filters.")
    st.stop()
    st.title("Sales Performance Dashboard")

total_revenue = filtered["Revenue"].sum()
total_profit = filtered["Profit"].sum()
avg_revenue = filtered["Revenue"].mean()

c1, c2, c3 = st.columns(3)
c1.metric("Total Revenue", f"{total_revenue:,.0f}")
c2.metric("Total Profit", f"{total_profit:,.0f}")
c3.metric("Average Order Revenue", f"{avg_revenue:,.0f}")

top_cat = filtered.groupby("Category")["Revenue"].sum().idxmax()
st.info(f"Highest revenue category in current selection: {top_cat}")
monthly_sales = filtered.groupby("Month", as_index=False)["Revenue"].sum()
fig_line = px.line(monthly_sales, x="Month", y="Revenue", markers=True, title="Revenue Trend by Month")
st.plotly_chart(fig_line, width="stretch")

cat_sales = filtered.groupby("Category", as_index=False)[["Revenue", "Profit"]].sum()
fig_bar = px.bar(cat_sales, x="Category", y="Revenue", barmode="group", title="Revenue by Category")
st.plotly_chart(fig_bar, width="stretch")

fig_scatter = px.scatter(
    filtered,
    x="Revenue",
    y="Profit",
    color="Category",
    trendline="ols",
    title="Revenue vs Profit",
)
st.plotly_chart(fig_scatter, width="stretch")
st.dataframe(filtered, width="stretch")

csv_data = filtered.to_csv(index=False).encode("utf-8")
st.download_button("Download Filtered CSV", data=csv_data, file_name="filtered_sales.csv", mime="text/csv")