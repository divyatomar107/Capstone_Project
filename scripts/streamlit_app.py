import streamlit as st
import pandas as pd
from datetime import datetime
import os
import subprocess

# -------------------------------
# Load KPI Data
# -------------------------------
df = pd.read_csv("../analytics/sales_cleaned.csv")

# KPIs
total_region = len(df)   # number of regions (or replace with order_id count if available)
total_sales = df["Total_sales"].sum()
avg_sales_overall = df["Avg_sales"].mean()

# Last backup time from log
backup_time = None
if os.path.exists("../logs/backup_log.txt"):   # Check if log file exists
    with open("../logs/backup_log.txt", "r") as file:      # Read the log file
       lines = file.readlines()         # Get all lines
if lines:
    last_line = lines[-1].strip()
    if " - " in last_line:
        backup_time = last_line.split(" - ")[0].strip()
   

# -------------------------------
# Dashboard UI
# -------------------------------
st.title("📊 Sales Dashboard")      

col1, col2, col3 = st.columns(3)
col1.metric("Total Regions", f"{total_region}")    #- st.metric is designed for numeric KPIs
col2.metric("Total Sales", f"{total_sales:.2f}")       #2f - formats the number with two decimal places
#col3.metric("Last Backup Time",backup_time) if backup_time else "No backup yet")
col3.text(f"Last Backup Time: \n{backup_time if backup_time else 'No backup yet'}") # Display last backup time or a message if no backup exists
#col3.markdown(f"**Last Backup Time:** {backup_time if backup_time else 'No backup yet'}")
#markdown- when you want formatted text, explanations, or styling beyond numbers.


# -------------------------------
# Revenue by Region Chart
# -------------------------------
st.header("Revenue by Region")     
st.bar_chart(df.set_index("Region")["Total_sales"])   # Set 'Region' as index for proper x-axis labeling and its total sales will be shown as a bar.

# -------------------------------
# Average Sales Table
# -------------------------------
st.header("Average Sales per Region")
st.dataframe(df[["Region", "Avg_sales"]])   # Display only relevant columns

# -------------------------------
# Display Anomaly Log
# -------------------------------
st.header("Detected Anomalies")
log_file = "../logs/anomaly.log"
if os.path.exists(log_file):
    with open(log_file, "r") as file:
        lines = file.readlines()

    # Filter only WARNING lines (anomalies)
    warning_lines = [line.strip() for line in lines if "WARNING" in line]

    if warning_lines:
        last_warning = warning_lines[-1]  # get the last warning line
        st.text_area("Warning", last_warning, height=100)
    else:
        st.write("✅ No warning anomalies detected")
else:
    st.write("No anomaly log found")


# -------------------------------
# Action Buttons
# -------------------------------
st.header("Actions")

colA, colB = st.columns(2)



if colA.button("🚀 Run ETL", key="run_etl"):
    st.info("Running ETL pipeline...")
    result=subprocess.run(["python", "extract_transform.py"], capture_output=True, text=True)
    if result.returncode == 0:
        st.success("✅ ETL completed successfully")
        st.text(result.stdout)
    else:
        st.error("❌ ETL failed")
        st.text(result.stderr)

if colB.button("💾 Run Backup", key="run_backup"):
    st.info("Running S3 backup...")
    result=subprocess.run(["python", "backup_s3.py", "--table", "SalesSummary", "--bucket", "sales-backup-bucket-2026"],capture_output=True, text=True)
    if result.returncode == 0:
        st.success("✅ Backup completed successfully")
        st.text(result.stdout)
    else:
        st.error("❌ Backup failed")
        st.text(result.stderr)
# -------------------------------
# Footer
# -------------------------------
st.markdown("---")    #adds a horizontal divider line.
st.caption(f"Dashboard last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


