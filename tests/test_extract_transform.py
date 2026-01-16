import os    # For file path operations
import pandas as pd
import pytest   # For testing framework
from scripts.extract_transform import connect_db, extract_sales, transform_sales, save_output

def test_connect_db_sqlite():
    engine = connect_db("sqlite:///sales.db")
    assert str(engine.url).endswith("sales.db")

def test_extract_sales_returns_dataframes(test_db):
    sales_df, customers_df = extract_sales(test_db)
    assert not sales_df.empty
    assert not customers_df.empty

    # Sales table schema
    assert "customer_id" in sales_df.columns
    assert "amount" in sales_df.columns

    # Customers table schema
    assert "name" in customers_df.columns
    assert "region" in customers_df.columns


def test_transform_sales_creates_expected_columns():
    # Sample data
    sales_df = pd.DataFrame({
        "customer_id": [101, 102, 103],
        "amount": [250, None, 300]
    })
    customers_df = pd.DataFrame({
        "customer_id": [101, 102, 103],
        "name": ["Alice", "Bob", "Charlie"],
        "region_cust": ["North", "South", "East"]
    })

    cleaned_df = transform_sales(sales_df, customers_df)
    assert "Region" in cleaned_df.columns
    assert "Total_sales" in cleaned_df.columns
    assert "Avg_sales" in cleaned_df.columns

def test_save_output_creates_file(tmp_path):
    df = pd.DataFrame({"Region": ["North"], "Total_sales": [100], "Avg_sales": [100]})
    output_file = tmp_path / "sales_cleaned.csv"
    save_output(df, output_path=str(output_file))
    assert os.path.exists(output_file)   #assert that the file was created
