"""
load_sqlite.py
Purpose: Load customers and sales CSVs into SQLite DB
"""

import os    # For path handling and os is operating system module in Python that provides a way of using operating system dependent functionality like reading or writing to the file system.
import pandas as pd
from sqlalchemy import create_engine

# ----------------------------
# Path Handling
# ----------------------------
# Get project root (one level up from scripts/)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # Navigate up to project root (- In Python, __file__ is a special variable that contains the 
#path of the current script file, and os.path.abspath(__file__) gives the absolute path of that file. and os.path.dirname() is used to get the directory name of the given path. By calling os.path.dirname() twice, we move up two levels in the directory structure to reach the project root.)
data_dir = os.path.join(project_root, "data")   # Data directory path

customers_path = os.path.join(data_dir, "customers.csv")   
sales_path = os.path.join(data_dir, "sales.csv")

print("📂 Project root:", project_root)
print("📂 Data directory:", data_dir)
print("➡️ Customers file:", customers_path)
print("➡️ Sales file:", sales_path)

# ----------------------------
# Load CSVs
# ----------------------------
customers = pd.read_csv(customers_path)
sales = pd.read_csv(sales_path)

print(f"✅ Loaded {len(customers)} customers and {len(sales)} sales records.")

# ----------------------------
# Create SQLite DB
# ----------------------------
engine = create_engine("sqlite:///sales.db")

customers.to_sql("customers", engine, index=False, if_exists="replace")
sales.to_sql("sales", engine, index=False, if_exists="replace")

print("🎉 Data successfully written to SQLite (sales.db)")