import boto3
import logging  
import csv    # For reading CSV files
import sys    # For command-line arguments
from decimal import Decimal
from botocore.exceptions import BotoCoreError, ClientError   # For handling AWS errors
import datetime

# ----------------------------
# Logging Configuration
# ----------------------------
logging.basicConfig(
    filename="../logs/migration.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ----------------------------
# Load Records from CSV
# ----------------------------
def read_csv(file_path):
    records = []   # List to hold records
    try:
        with open(file_path, mode="r", newline="") as csvfile:   # Open CSV file for reading, with newline='' to handle newlines correctly across different OS., with statement ensures proper file closure after reading.
            reader = csv.DictReader(csvfile)    # Create a CSV dictionary reader
            for row in reader:
                record = {
                    "Region": row["Region"],
                    "Total_sales": Decimal(str(row["Total_sales"])),
                    "Avg_sales": Decimal(str(row["Avg_sales"]))
                }
                records.append(record)
        logging.info(f"Loaded {len(records)} records from {file_path}")
    except Exception as e:
        logging.error(f"Error reading CSV {file_path}: {str(e)}")
    return records

# ----------------------------
# Batch Insert with Logging
# ----------------------------
def load_records(records, table_name):
    dynamodb = boto3.resource("dynamodb", region_name="ap-south-1")  # adjust region
    table = dynamodb.Table(table_name)

    success_count = 0
    failure_count = 0

    try:
        with table.batch_writer() as batch:
            for record in records:
                try:
                    batch.put_item(Item=record)
                    success_count += 1
                    logging.info(f"SUCCESS: Inserted record for {record['Region']}")
                except Exception as e:
                    failure_count += 1
                    logging.error(f"FAILURE: Record {record['Region']} - {str(e)}")

    except (BotoCoreError, ClientError) as e:    # Handle AWS batch writer errors
        logging.critical(f"Batch operation failed: {str(e)}")

    logging.info(
        f"Migration completed at {datetime.datetime.now()} | "
        f"Success: {success_count}, Failures: {failure_count}"
    )
    
###Main Wrokflow####

if __name__ == "__main__":     # Entry point for script
    if len(sys.argv) < 3:     # Expecting CSV file path and DynamoDB table name as arguments
        print("Usage: python load_dynamodb.py <csv_file> <table_name>")
        sys.exit(1)

    csv_file = sys.argv[1]    # CSV file path
    table_name = sys.argv[2]   # DynamoDB table name

    records = read_csv(csv_file)
    if records:
        load_records(records, table_name)

"""
- sys.argv is a list of command‑line arguments:
- sys.argv[0] → the script name (load_dynamodb.py)
- sys.argv[1] → first argument (CSV file path)
- sys.argv[2] → second argument (DynamoDB table name)
- This check ensures the user provided at least 2 arguments (CSV + table name).
- If not, it prints a usage message and exits with status code 1 (indicating an error).

"""
