"""
extract_transform.py
Day 1–2: Extract + Transform
Author: Divya
Description: Connect to SQL DB, extract sales/customers data,
clean & aggregate with Pandas, and export to CSV.
"""

import logging     # For logging progress and errors (The logging module provides a standard way to record messages about what your program is doing.)
from sqlalchemy import create_engine
import pandas as pd

# ----------------------------
# Logging Setup
# ----------------------------
logging.basicConfig(    # Configure the logging system to write logs to a file named 'extract_transform.log' in the 'logs' directory.
    filename="../logs/extract_transform.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"  # Log format with timestamp, log level(INFO, WARNING, ERROR), and message
)

# ----------------------------
# Modular Functions
# ----------------------------

def connect_db(db_url: str):
    """
    Connect to SQLite/Postgres using SQLAlchemy.
    Example db_url:
      - SQLite: 'sqlite:///sales.db'
      - Postgres: 'postgresql://user:password@localhost:5432/salesdb'
    """
    try:
        engine = create_engine(db_url)
        logging.info("Database connection established.")
        return engine
    except Exception as e:
        logging.error(f"DB connection failed: {e}")
        raise


def extract_sales(engine):
    """
    Extract sales and customers tables into Pandas DataFrames.
    """
    try:
        sales_df = pd.read_sql("SELECT * FROM sales", engine)
        customers_df = pd.read_sql("SELECT * FROM customers", engine)
        logging.info(f"Extracted {len(sales_df)} sales rows and {len(customers_df)} customers rows.")
        return sales_df, customers_df
    except Exception as e:
        logging.error(f"Data extraction failed: {e}")
        raise


def transform_sales(sales_df, customers_df):
    """
    Clean, join, and aggregate sales data.
    """
    try:
        # Handle nulls
        sales_df_null = sales_df.dropna(subset=["amount"])   # Drop rows where 'amount' is null
        sales_df["amount"] = sales_df_null["amount"].fillna(0)  # Fill remaining nulls in 'amount' with 0

        # Join with customers
        merged_df = pd.merge(sales_df, customers_df, on="customer_id", how="left", suffixes=("_sales", "_cust"))  
        """suffixes to differentiate columns from both DataFrames 
        both sales_df and customers_df contain a region column. When you merge them, Pandas automatically renames them to avoid collision:
        - region_x → from sales_df
        - region_y → from customers_df
        That’s why merged_df.groupby("region") fails with a KeyError.
  """
        logging.info(f"Merged columns: {list(merged_df.columns)}")


        # Aggregations: total sales per region
        agg_df = (
            merged_df.groupby("region_cust")
            .agg(Total_sales=("amount", "sum"), Avg_sales=("amount", "mean"))
            .reset_index()    # Reset index to turn groupby object back to DataFrame
        )
        
# Rename region_cust → region
        agg_df.rename(columns={"region_cust": "Region"}, inplace=True)


        # Validation checks
        logging.info(f"Rows before cleaning: {len(sales_df)}")
        logging.info(f"Rows after join: {len(merged_df)}")
        logging.info(f"Aggregated rows: {len(agg_df)}")

        return agg_df
    except Exception as e:
        logging.error(f"Transformation failed: {e}")
        raise


def save_output(df, output_path="../analytics/sales_cleaned.csv"):
    """
    Save cleaned/aggregated DataFrame to CSV.
    """
    try:
        df.to_csv(output_path, index=False)
        logging.info(f"Output saved to {output_path}")
    except Exception as e:
        logging.error(f"Saving output failed: {e}")
        raise


# ----------------------------
# Main Workflow
# ----------------------------
if __name__ == "__main__":    # Execute only if run as a script
    # Example: SQLite DB
    engine = connect_db("sqlite:///sales.db")

    sales_df, customers_df = extract_sales(engine)
    cleaned_df = transform_sales(sales_df, customers_df)

    save_output(cleaned_df)
	
	
	
    logging.info("ETL process completed successfully.")

print("ETL pipeline finished successfully. sales_cleaned.csv written to analytics/")