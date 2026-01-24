import streamlit as st
import pandas as pd

# Page setup
st.set_page_config(page_title="Streaming Dashboard", layout="wide")   # Wide layout for better space utilization,- The page_title sets the tab label in the browser
st.title("📊 Real-Time Streaming Dashboard")
st.write("Visualizing Kafka pipeline outputs from `etl_output.csv`.")

# Manual refresh button
if st.button("🔄 Refresh Data"):
    st.rerun()

# Load CSV safely
try:
    df = pd.read_csv("../analytics/etl_output.csv")
except FileNotFoundError:
    st.error("❌ File not found: Make sure `etl_output.csv` exists in ../analytics/")
    st.stop()
except pd.errors.EmptyDataError:
    st.warning("⚠️ CSV file is empty. Waiting for consumer to write data...")
    st.stop()

# Normalize column names
df.columns = df.columns.str.strip().str.lower()  # lowercase and strip spaces

# Convert timestamp
df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")   # coerce invalid parsing to NaT
df = df.dropna(subset=["timestamp"])
df["minute"] = df["timestamp"].dt.strftime("%Y-%m-%d %H:%M")

# Split by topic
orders_df = df[df["topic"] == "orders"].copy()   
summary_df = df[df["topic"] == "sales_summary"].copy()

# --- ORDERS SECTION ---
st.header("🛒 Orders Stream")

if not orders_df.empty:
    orders_per_minute = orders_df.groupby("minute")["order_id"].count().reset_index()
    st.subheader("Orders per Minute")
    st.line_chart(orders_per_minute.set_index("minute"))

    revenue_per_minute = orders_df.groupby("minute")["amount"].sum().reset_index()
    st.subheader("Revenue Trends")
    st.area_chart(revenue_per_minute.set_index("minute"))

    event_counts = orders_df["event_type"].value_counts()
    st.subheader("Event Type Distribution")
    st.bar_chart(event_counts)

    avg_order_value = orders_df["amount"].mean()
    st.metric("Average Order Value", f"₹{avg_order_value:.2f}")
else:
    st.info("No order data available yet.")

# --- SALES SUMMARY SECTION ---
st.header("🌍 Regional Sales Summary")

if not summary_df.empty:
    st.subheader("Total Sales by Region")
    st.bar_chart(summary_df.set_index("region")["total_sales"])

    st.subheader("Average Sales by Region")
    st.bar_chart(summary_df.set_index("region")["avg_sales"])

    st.subheader("Regional Comparison")
    st.bar_chart(summary_df.set_index("region")[["total_sales", "avg_sales"]])
else:
    st.info("No sales summary data available yet.")

# --- RAW DATA TABLE ---
st.header("📑 Raw Data Preview")
st.dataframe(df)

# Last updated indicator
st.caption(f"Last updated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")