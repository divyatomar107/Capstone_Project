import boto3
import json     # Used to serialize Python dictionaries (DynamoDB items) into JSON strings
import argparse  #Enables command‑line arguments so the script is flexible (table and bucket names are passed at runtime).
from datetime import datetime   # For timestamping the backup files
import os

def backup_to_s3(table_name, bucket_name):
    dynamodb = boto3.resource("dynamodb")
    table = dynamodb.Table(table_name)

    # Scan the table
    response = table.scan()    #retrieves up to 1 MB of items in one call,.
    items = response.get("Items", [])  # Collect all items

    # Serialize to JSON
    json_data = json.dumps(items, default=str, indent=2)   # Convert items to JSON string

    # Timestamped folder
    date_str = datetime.now().strftime("%Y-%m-%d")
    key = f"backup/{date_str}/{table_name}.json"

    # Upload to S3
    s3 = boto3.client("s3")
    s3.put_object(Bucket=bucket_name, Key=key, Body=json_data)

    # ✅ Write to backup log
    os.makedirs("logs", exist_ok=True)
    log_entry = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - Backup complete: s3://{bucket_name}/{key}\n"
    with open("../logs/backup_log.txt", "a") as log_file:   #- open() with "a" means append mode — new entries are added to the end of the file without overwriting old ones
        log_file.write(log_entry)

    print(log_entry.strip())


    print(f"Backup complete: s3://{bucket_name}/{key}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Backup DynamoDB table to S3")
    parser.add_argument("--table", required=True, help="DynamoDB table name")
    parser.add_argument("--bucket", required=True, help="S3 bucket name")
    args = parser.parse_args()   #

    backup_to_s3(args.table, args.bucket)