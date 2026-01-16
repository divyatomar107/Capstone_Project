from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum as _sum, avg as _avg, round
import findspark
findspark.init()
from pyspark.sql.functions import when    # Added import for 'when' function

def main():
    # 1. Initialize Spark
    spark = SparkSession.builder.appName("RegionSalesAnalytics").getOrCreate()

    #- Sets up S3 access using the Hadoop s3a connector.
    import os
    hadoop_conf = spark._jsc.hadoopConfiguration()
    hadoop_conf.set("fs.s3a.access.key", os.environ["AWS_ACCESS_KEY_ID"])
    hadoop_conf.set("fs.s3a.secret.key", os.environ["AWS_SECRET_ACCESS_KEY"])
    hadoop_conf.set("fs.s3a.endpoint", "s3.ap-south-1.amazonaws.com")

    # 2. Read JSON backup from S3 
    # Adjust bucket/date path to match your backup
    df = spark.read.option("multiline", "true").json("s3a://sales-backup-bucket-2026/backup/2026-01-10/SalesSummary.json")

    # 3. Cast numeric fields from string to double
    df = df.withColumn("Total_sales", col("Total_sales").cast("double")).withColumn("Avg_sales", col("Avg_sales").cast("double"))

    # 4a. Ranking & Comparison → Top regions by total sales
    top_regions = df.orderBy(col("Total_sales").desc())

    # 4b. Contribution Analysis → % contribution of each region
    total_sum = df.agg(_sum("Total_sales").alias("grand_total")).collect()[0]["grand_total"]
    contribution = df.withColumn("Contribution_pct", round((col("Total_sales") / total_sum) * 100, 2))

    # 4c. Segmentation → High / Mid / Low performers
    mean_sales = df.agg(_avg("Total_sales").alias("mean_sales")).collect()[0]["mean_sales"]
    segmentation = df.withColumn(
    "Performance_Tier",
    when(col("Total_sales") >= mean_sales, "High").otherwise("Low"))


    # 5. Write results to CSV and Parquet
    top_regions.write.csv("../analytics/top_regions.csv", header=True, mode="overwrite")
    top_regions.write.parquet("../analytics/top_regions.parquet", mode="overwrite")

    contribution.write.csv("../analytics/region_contribution.csv", header=True, mode="overwrite")
    contribution.write.parquet("../analytics/region_contribution.parquet", mode="overwrite")

    segmentation.write.csv("../analytics/segmentation.csv", header=True, mode="overwrite")
    segmentation.write.parquet("../analytics/segmentation.parquet", mode="overwrite")

    print("Analytics complete: results saved to analytics/ folder")

    # 6. Stop Spark
    spark.stop()

if __name__ == "__main__":
    main()