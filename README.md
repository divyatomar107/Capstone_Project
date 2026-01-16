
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
 




