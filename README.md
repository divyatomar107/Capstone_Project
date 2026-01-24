
Capstone Project — Data Pipeline and Analytics
=============================================

Overview
--------
This repository contains a small data pipeline and analytics demo used for a capstone project. It extracts, transforms, and loads sales and customer data into different targets (SQLite, DynamoDB) and includes simple analytics scripts.

Key Components
--------------
- `data/`: source CSV files (`sales.csv`, `customers.csv`).
- `analytics/`: precomputed analytics CSVs (`monthly_trends.csv`, `top_regions.csv`).
- `scripts/`: ETL and utility scripts (`extract_transform.py`, `load_sqlite.py`, `load_dynamodb.py`, `backup_s3.py`, `spark_analytics.py`).
- `tests/`: unit tests for ETL and analytics.

Quick Start
-----------
Requirements: Python 3.8+ and the packages in `requirements.txt`.

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Capstone Project — Data Pipeline and Analytics
=============================================

Overview
--------
This repository demonstrates a lightweight, reproducible data pipeline and analytics flow for a capstone project. It includes example ETL scripts, loaders for local and cloud targets, and simple analytics outputs for rapid inspection.

Project goals
-------------
- Provide a clear, testable ETL flow from CSV sources to destination systems.
- Produce small analytics artifacts suitable for demonstration and validation.
- Give contributors a concise developer guide to extend functionality safely.

Repository layout
-----------------
- `data/` — source CSVs and cleaned outputs (e.g., `sales.csv`, `customers.csv`).
- `analytics/` — analytics CSV outputs (e.g., `monthly_trends.csv`, `top_regions.csv`).
- `scripts/` — ETL and helper scripts (`extract_transform.py`, `load_sqlite.py`, `load_dynamodb.py`, `backup_s3.py`, `spark_analytics.py`, `update_readme.py`).
- `tests/` — unit tests for transformations and loaders.

Requirements
------------
- Python 3.8+ (3.10+ recommended)
- Install dependencies with:

```bash
python -m pip install -r requirements.txt
```

Quick start
-----------
Generate cleaned data, then load into SQLite:

```bash
python scripts/extract_transform.py
python scripts/load_sqlite.py
```

Run tests:

```bash
python -m pytest -q
```

Key scripts (what they do)
-------------------------
- `scripts/extract_transform.py` — Extracts and cleans raw CSVs. Handles data type conversion and missing values. Extend this script to change cleaning rules.
- `scripts/load_sqlite.py` — Creates SQLite schema and bulk-loads cleaned CSVs into a local database.
- `scripts/load_dynamodb.py` — Loads analytics or sales data into DynamoDB. Includes:
	- Logging to `logs/migration.log` for all operations (success/failure).
	- Batch insert with error handling and summary reporting.
	- Usage: `python scripts/load_dynamodb.py <csv_file> <table_name>`
	- Requires AWS credentials and a DynamoDB table in `ap-south-1` region (can be changed in script).
- `scripts/backup_s3.py` — Uploads backups to S3 (AWS credentials required).
- `scripts/spark_analytics.py` — Spark-based analytics jobs for larger datasets (requires Spark). Now uses environment variables (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`) for S3 access. Do not hardcode credentials. See script for details.
- `scripts/update_readme.py` — Updates README data snapshot with file counts and timestamps.

Developer workflow
------------------
1. Create a feature branch for changes.
2. Add or update tests in `tests/` for any new behavior.
3. Run `scripts/extract_transform.py` to regenerate data if needed.
4. Run `scripts/update_readme.py` to refresh the README snapshot during development.
5. Open a PR; CI should run tests automatically.

Config and secrets
------------------
- Do not commit credentials. Use environment variables for AWS and other secrets. For Spark S3 access, set `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` in your environment before running analytics scripts.
- Consider using a `.env` (not committed) or a secrets manager in CI.

README snapshot (auto-updated)
-----------------------------
The section between the markers is updated by `scripts/update_readme.py`.

<!--DATA-SNAPSHOT-START-->
Updated: 2026-01-09T08:28:49.653210Z
- data/sales.csv: 30 rows (excluding header)
- data/customers.csv: 20 rows (excluding header)
- analytics/monthly_trends.csv: 0 rows (excluding header)
- analytics/top_regions.csv: 0 rows (excluding header)
- backup/2026-01-07/sales.json: unreadable
<!--DATA-SNAPSHOT-END-->

Scheduling continuous updates
-----------------------------
- Windows: use Task Scheduler to run `python scripts/update_readme.py` at a set interval.
- Linux/macOS: add a `cron` job that runs the same command.

CI / automation suggestions
---------------------------
- Add a GitHub Actions workflow to run `pytest` on push/PRs and (optionally) run `scripts/update_readme.py` on a schedule.
- If enabling auto-commits of snapshot changes, create a separate branch and open automated PRs to avoid noisy commits on main.

Testing
-------
- Unit tests are in `tests/`. Keep transformations small and easily testable. Use sample CSV fixtures for deterministic tests.

**Note:** PySpark tests may not run natively on Windows due to missing `UnixStreamServer` in the Python standard library. For full compatibility, use WSL or Docker with a Linux image.

Contributing
------------
Fork, add a branch, implement changes with tests, run the updater locally, then open a PR.

Contact
-------
Project owner: You (update as needed)


#############

# ETL → DynamoDB → S3 → PySpark Analytics

## 📖 Overview
This project demonstrates a complete **ETL (Extract, Transform, Load) pipeline** with cloud integration and big‑data analytics.  
The workflow moves data from a relational database into **AWS DynamoDB**, backs it up to **Amazon S3**, and performs analytics using **PySpark**.

**Pipeline Flow:**
1. **Extract & Transform (Day 1–2)**  
   - Connect to SQLite/Postgres using SQLAlchemy.  
   - Query `sales` and `customers` tables with Pandas.  
   - Clean data (handle nulls, joins, aggregations).  
   - Deliverable: `sales_cleaned.csv`.

2. **Load into DynamoDB (Day 3)**  
   - Insert records using `boto3` with `batch_writer()`.  
   - Handle numeric precision with `Decimal`.  
   - Logging for success/failure with timestamps.  
   - Deliverable: `load_dynamodb.py` + `migration.log`.

3. **Backup to S3 (Day 4)**  
   - Scan DynamoDB table and serialize items into JSON.  
   - Upload backups to S3 with timestamped folders.  
   - CLI arguments for table/bucket flexibility.  
   - Deliverable: `backup_s3.py` + example backup file in S3.

4. **PySpark Analytics (Day 5–6)**  
   - Read JSON backup from S3 into Spark DataFrame.  
   - Flatten nested DynamoDB JSON.  
   - Perform aggregations:  
     - Top regions by sales.  
     - Monthly sales trends.  
   - Save results in both CSV and Parquet formats.  
   - Deliverable: `spark_analytics.py` + outputs in `analytics/`.

                     ┌───────────────┐
                │   Raw Data    │
                └───────┬──────┘
                        │
                        ▼
                ┌───────────────┐
                │   ETL (Pandas)│
                │ extract_transform.py │
                └───────┬──────┘
                        │
                        ▼
                ┌───────────────┐
                │  DynamoDB     │
                │ load_dynamodb.py │
                └───────┬──────┘
                        │
                        ▼
                ┌───────────────┐
                │     S3 Backup │
                │ backup_s3.py  │
                └───────┬──────┘
                        │
                        ▼
                ┌───────────────┐
                │ PySpark        │
                │ spark_analytics.py │
                └───────┬──────┘
                        │
                        ▼
                ┌───────────────┐
                │ Analytics CSV │
                │ top_regions.csv │
                └───────────────┘


---

## ✨ Features
- Modular scripts with reusable functions.
- Logging for validation, success/failure, and recruiter‑friendly polish.
- CLI arguments for flexibility in backups.
- Outputs in multiple formats (CSV + Parquet).
- End‑to‑end demonstration of **data engineering skills** across SQL, AWS, and PySpark.

---

## 🚀 How to Run
1. **Extract & Transform**
   ```bash
   python extract_transform.py
2. Load into DynamoDB
python load_dynamodb.py
3. Backup to S3
python backup_s3.py --table Sales --bucket my-etl-backups
4. Run PySpark Analytics
spark-submit spark_analytics.py



📅 Week 2 – Day‑1: Monitoring Foundations
🎯 Objective
Establish a monitoring script that connects to CloudWatch, fetches DynamoDB read/write capacity metrics, and logs anomalies when utilization exceeds defined thresholds.
🐍 Script (scripts/monitoring.py)
- Uses boto3 to connect to CloudWatch.
- Fetches metrics: ConsumedReadCapacityUnits and ConsumedWriteCapacityUnits.
- Compares against thresholds defined in config/monitoring_config.json.
- Logs anomalies into logs/anomaly.log with timestamps.
Example log entry:
2026-01-12 22:05:00 - WARNING - Anomaly detected: ConsumedReadCapacityUnits utilization 85% exceeds 80%


🧪 Testing
- Local mock testing: Replace metric fetch with mock_metrics.py to simulate anomalies.
- Small DynamoDB table: Run script against a test table to confirm CloudWatch integration.
🔗 Integration with Week 1
- Week 1 ETL scripts ingest data into DynamoDB.
- Week 2 monitoring ensures those tables remain performant.
- Anomalies provide feedback on scaling needs, preventing ETL bottlenecks.
flowchart LR
    A[DynamoDB Tables] -->|ETL Ingestion| B[S3 Storage]
    B -->|Transform| C[PySpark Analytics]
    C --> D[Recruiter-Friendly Outputs]

    A -->|Monitoring.py| E[CloudWatch Metrics]
    E -->|Threshold Check| F[Anomaly Logs]

Here’s a short case study example you can add to your README to show recruiters why monitoring is required in a real‑world scenario:

📖 Case Study: Why Monitoring DynamoDB Matters
Imagine an e‑commerce platform running a flash sale. During peak traffic, thousands of customers are trying to place orders at the same time. The ETL pipeline ingests transaction data into DynamoDB tables, which then feed downstream analytics for inventory and revenue tracking. @Without Monitoring
- DynamoDB read/write capacity silently exceeds limits.
- Requests get throttled, causing delays in order processing.
- ETL jobs fail to load complete data into S3.
- Analytics dashboards show incomplete or stale metrics, leading to poor business decisions.
@With Monitoring
- CloudWatch metrics detect utilization >80%.
- Anomaly is logged in anomaly.log and alerts are triggered.
- Engineers scale DynamoDB capacity or enable auto‑scaling- before customers notice.
- ETL pipeline continues smoothly, ensuring accurate, real‑time analytics.
👉 Business Impact: Monitoring prevents downtime, protects revenue, and ensures the pipeline remains resilient and reliable even under sudden workload spikes.
 

DynamoDB Capacity Monitoring Script
This Python script monitors AWS DynamoDB read/write capacity utilization using CloudWatch metrics. It logs anomalies to a file and can optionally send SNS notifications when thresholds are exceeded.

🚀 Features
- Fetches ConsumedReadCapacityUnits and ConsumedWriteCapacityUnits from CloudWatch.
- Logs anomalies to ../logs/anomaly.log with timestamps and severity levels.
- Configurable thresholds for anomaly detection.
- Optional SNS integration for real‑time alerts.
- Test mode for simulating anomalies without hitting AWS.


📊 Sales Dashboard
A Streamlit dashboard that visualizes cleaned sales data, tracks anomalies, and integrates with ETL and backup scripts. This project demonstrates end‑to‑end data engineering workflows with real‑time monitoring and automation.

🚀 Features
- KPIs at a glance:
- Total regions
- Total sales
- Last backup time
- Charts & Tables:
- Revenue by region (bar chart)
- Average sales per region (interactive table)
- Anomaly Detection:
- Reads from ../logs/anomaly.log
- Displays latest warnings or ✅ confirms no anomalies
- Action Buttons:
- 🚀 Run ETL pipeline (extract_transform.py)
- 💾 Run S3 backup (backup_s3.py)
- Operational Health:
- Shows last refresh timestamp
- Logs backup activity in ../logs/backup_log.txt


📤 Kafka Producer for Orders & Sales Summary
This Python script demonstrates a Kafka producer workflow that:
- Ensures required topics exist (orders, sales_summary).
- Streams real‑time order events.
- Publishes ETL output from a cleaned sales CSV.
- Uses JSON serialization for structured messaging.

🚀 Features
- Topic Management: Automatically creates topics if they don’t exist.
- Order Events: Sends sample order transactions with timestamps.
- Sales Summary Events: Reads from ../analytics/sales_cleaned.csv and streams rows to Kafka.
- Robustness: Handles missing CSV files gracefully.
- Serialization: Converts Python dictionaries to JSON for Kafka messages.

📥 Kafka Consumer for Orders & Sales Summary
This Python script demonstrates a Kafka consumer workflow that:
- Listens to the orders and sales_summary topics.
- Deserializes JSON messages into Python dictionaries.
- Writes structured data into a CSV sink file (etl_output.csv).
- Provides a unified dataset for downstream analytics and dashboards.

🚀 Features
- Multi‑topic consumption: Subscribes to both orders and sales_summary.
- JSON deserialization: Converts Kafka messages into Python dicts.
- ETL sink: Writes messages into ../analytics/etl_output.csv with consistent schema.
- Immediate persistence: Flushes data after each write to ensure durability.
- Logging to console: Prints confirmation for each message written


📊 Real‑Time Streaming Dashboard
A Streamlit dashboard that visualizes Kafka pipeline outputs written to etl_output.csv. This project demonstrates how to build a real‑time analytics layer on top of streaming data pipelines.

🚀 Features
- Orders Stream:
- Orders per minute (line chart)
- Revenue trends (area chart)
- Event type distribution (bar chart)
- Average order value (metric card)
- Sales Summary:
- Total sales by region
- Average sales by region
- Regional comparison (side‑by‑side bar chart)

- Raw Data Preview:
- Interactive table showing the latest Kafka consumer output
- Operational Health:
- Manual refresh button (🔄 Refresh Data)
- Last updated timestamp indicator

Week -3

🏗️ What is a Data Warehouse?
- A data warehouse is like a big storage system designed specifically for analytics (not day‑to‑day transactions).
- Think of it as a library of cleaned, organized data where you can run powerful queries to answer business questions.
- Examples: Amazon Redshift, Snowflake, Google BigQuery.

🔹 Why Do We Integrate With a Warehouse?
Right now, your pipeline is producing CSV files and showing them in a Streamlit dashboard. That’s great for small demos, but in real companies:
- Data comes in huge volumes (millions of rows).
- CSVs are not efficient for complex queries (like “sales by region over 2 years”).
- Warehouses are optimized for fast queries, joins, and aggregations.
👉 Integration means: loading your pipeline’s output into a warehouse so you can do deeper analytics.

🔹 How It Works (Simple Flow)
- Data lands in S3 (your cloud storage bucket).
- Warehouse loads it:
- Redshift: COPY command pulls CSV/Parquet from S3.
- Snowflake: COPY INTO from a stage linked to S3.
- Data model:
- Organize into fact tables (sales transactions) and dimension tables (customers, products).
- This is called a star schema.
- Analytics views:
- Create SQL views like sales_summary to quickly answer questions.
- Example: “Show total sales per region and average order value.”

🔹 Benefits
- Scalability: Handles billions of rows.
- Speed: Queries run much faster than on raw CSVs.
- Structure: Star schema makes data easy to understand.
- Integration: Dashboards (like Streamlit, Power BI, Tableau) can connect directly to the warehouse.

📊 Beginner Analogy
Imagine you’re running a shop:
- CSV files = your handwritten notebooks of daily sales.
- Warehouse = a digital accounting system where all notebooks are typed in, organized, and searchable.
- With the warehouse, you can instantly ask:
- “What’s my best‑selling product this year?”
- “Which region spends the most?”
- “What’s the average order value per customer segment?”

🪣 S3 Buckets (Storage)
- What S3 does: It’s like a giant hard drive in the cloud. You can dump files there — CSVs, Parquet, JSON, images, logs, anything.
- Strengths:
- Cheap, durable storage.
- Great for keeping raw data, backups, or staging files.
- Limitations:
- S3 doesn’t “understand” your data — it just stores files.
- You can’t easily run complex SQL queries directly on S3.
- Joins, aggregations, analytics are slow or require extra tools.
🏗️ Data Warehouse (Analytics)
- What a warehouse does: It’s like a specialized database built for analytics.
- Strengths:
- Optimized for fast queries across billions of rows.
- Lets you design schemas (fact + dimension tables).
- Supports SQL views for business reporting.
- Connects easily to dashboards (Streamlit, Power BI, Tableau).
- Limitations:
- Costs more than raw storage.
- Not meant for storing unstructured files (images, logs).

🔄 Why Use Both Together
Think of it like this:
- S3 = your raw data lake (cheap storage, staging area).
- Warehouse = your analytics brain (structured, fast queries).
👉 Typical flow:
- Raw data lands in S3 (from Kafka, backups, ETL).
- Warehouse loads structured tables from S3.
- Analysts run SQL queries on the warehouse.
- Dashboards connect to the warehouse for real‑time insights.

📊 Beginner Analogy
- S3 bucket = a big box where you throw all receipts from your shop.
- Warehouse = an accountant’s system where receipts are organized into tables (sales, customers, products) so you can instantly ask:
- “What’s my total revenue by region?”
- “Which product category is growing fastest?”
- “What’s the average order value?”

 Recruiter‑Ready Talking Point
“S3 is great for storing raw data, but a warehouse like Redshift or Snowflake lets me structure that data into a star schema and run fast SQL analytics. Together, they form a modern data lake + warehouse architecture.”



Week 3: Warehouse Integration
Day 1: Warehouse Setup
- Decide between Redshift Serverless or Snowflake Trial.
- Create the warehouse instance (Redshift clusterless endpoint or Snowflake account).
- Configure IAM roles (Redshift) or storage integration (Snowflake) for S3 access.
- Verify connectivity with a simple SELECT 1;

CREATE WAREHOUSE SALES_WH
WITH WAREHOUSE_SIZE = 'X-SMALL'
AUTO_SUSPEND = 300
AUTO_RESUME = TRUE;

- CREATE WAREHOUSE SALES_WH
Creates a new virtual warehouse named SALES_WH.
👉 In Snowflake, a warehouse is the compute engine that runs your queries. Without it, you can’t process data.
- WAREHOUSE_SIZE = 'X-SMALL'
Sets the compute size to extra small.
👉 This controls how much CPU/memory Snowflake allocates. Smaller size = fewer credits used. Perfect for trial and learning.
- AUTO_SUSPEND = 300
Suspends the warehouse after 300 seconds (5 minutes) of inactivity.
👉 Saves credits by automatically pausing when you’re not running queries.
- AUTO_RESUME = TRUE
Automatically resumes the warehouse when you run a query.
👉 No need to manually start it — Snowflake wakes it up for you

CREATE DATABASE sales_db;
- Creates a new database called sales_db.
- Think of a database as a container for schemas and tables. It’s the top‑level organization unit in Snowflake

USE DATABASE sales_db;
- Switches your active context to the sales_db database.
- This means all subsequent commands will apply inside this database.

CREATE SCHEMA analytics;
- Creates a schema named analytics inside sales_db.
- A schema is like a folder inside the database where you group related tables and views.
- Example: You might have analytics.fact_sales and analytics.dim_customer.

USE SCHEMA analytics;
- Switches your active context to the analytics schema.
- Now, when you create tables, they’ll live inside sales_db.analytics.

SELECT 1;
- A simple test query.
- If it returns 1, it confirms your warehouse is working and connected properly

“I created a Snowflake database and schema to organize my warehouse, and verified connectivity with test queries. This demonstrates my ability to structure cloud data environments for analytics.”




