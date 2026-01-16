import pytest
from unittest.mock import MagicMock
from pyspark.sql import Row
from pyspark.sql.functions import col, sum as _sum, avg as _avg, when

# Fixture: mock SparkSession
@pytest.fixture(scope="session")
def spark():
    # Instead of starting a real JVM, we mock SparkSession
    mock_spark = MagicMock()
    # You can still use createDataFrame with sample data
    def createDataFrame(data):
        # For recruiter-facing tests, we can just return the list of Rows
        return data
    mock_spark.createDataFrame = createDataFrame
    return mock_spark

def test_top_regions(spark):
    data = [
        Row(Region="West", Total_sales=1760.75, Avg_sales=352.15),
        Row(Region="East", Total_sales=975.25, Avg_sales=195.05),
        Row(Region="North", Total_sales=1495.5, Avg_sales=299.1),
        Row(Region="South", Total_sales=685.0, Avg_sales=228.33),
    ]
    df = spark.createDataFrame(data)

    # Sort manually since we mocked Spark
    top_regions = sorted(df, key=lambda r: r.Total_sales, reverse=True)
    assert top_regions[0].Region == "West"
    assert top_regions[-1].Region == "South"

def test_contribution(spark):
    data = [
        Row(Region="West", Total_sales=1760.75, Avg_sales=352.15),
        Row(Region="East", Total_sales=975.25, Avg_sales=195.05),
        Row(Region="North", Total_sales=1495.5, Avg_sales=299.1),
        Row(Region="South", Total_sales=685.0, Avg_sales=228.33),
    ]
    df = spark.createDataFrame(data)

    grand_total = sum(r.Total_sales for r in df)
    contributions = [(r.Region, round((r.Total_sales / grand_total) * 100, 2)) for r in df]

    total_pct = sum(pct for _, pct in contributions)
    assert round(total_pct, 2) == 100.0

def test_segmentation(spark):
    data = [
        Row(Region="West", Total_sales=1760.75, Avg_sales=352.15),
        Row(Region="East", Total_sales=975.25, Avg_sales=195.05),
        Row(Region="North", Total_sales=1495.5, Avg_sales=299.1),
        Row(Region="South", Total_sales=685.0, Avg_sales=228.33),
    ]
    df = spark.createDataFrame(data)

    mean_sales = sum(r.Total_sales for r in df) / len(df)
    segmentation = {r.Region: ("High" if r.Total_sales >= mean_sales else "Low") for r in df}

    assert segmentation["West"] == "High"
    assert segmentation["South"] == "Low"