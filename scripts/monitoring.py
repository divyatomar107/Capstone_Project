import boto3
import logging
import argparse
from datetime import datetime, timedelta

# ---------------------------
# 1. Logging Setup
# ---------------------------
logging.basicConfig(
    filename="../logs/anomaly.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logging.info("Monitoring script started successfully")

# ---------------------------
# 2. CloudWatch Client
# ---------------------------
def fetch_dynamodb_metrics(table_name, region):
    """Fetch DynamoDB read/write capacity utilization metrics from CloudWatch."""
    cloudwatch = boto3.client("cloudwatch", region_name=region)
    metrics = {}
    for metric in ["ConsumedReadCapacityUnits", "ConsumedWriteCapacityUnits"]:
        response = cloudwatch.get_metric_statistics(
            Namespace="AWS/DynamoDB",   #the service namespace
            MetricName=metric,       # the metric name
            Dimensions=[{"Name": "TableName", "Value": table_name}],
            StartTime=datetime.utcnow()- timedelta(minutes=10),   # Use current time without microseconds
            EndTime=datetime.utcnow(),    # current time
            Period=60,      # 1-minute granularity
            Statistics=["Average"]  # average statistic
        )
        datapoints = response.get("Datapoints", [])     # -  tries to fetch the "Datapoints" key from the response.
        metrics[metric] = datapoints[-1]["Average"] if datapoints else 0   # Get latest average or 0
    return metrics

# ---------------------------
# 3. Check Thresholds
# ---------------------------
# def check_thresholds(metrics, thresholds, table_name, region):
#     """Compare metrics against thresholds and log anomalies with context."""
#     for metric, value in metrics.items():  # Iterate over each metric (- returns a list of key–value pairs from the dictionary)
#         threshold = thresholds.get(metric, 80)  # - tries to fetch the value for key from the dictionary,if value exists else default to 80 if not defined
#         if value > threshold:
#             logging.warning(
#                 f"ANOMALY: table={table_name} region={region} metric={metric} "
#                 f"value={value} threshold={threshold} status=EXCEEDED"
#             )
#         else:
#             logging.info(
#                 f"OK: table={table_name} region={region} metric={metric} "
#                 f"value={value} threshold={threshold} status=WITHIN_LIMIT"
#             )

# ---------------------------
# 3. Check Thresholds + SNS
# ---------------------------
def check_thresholds(metrics, thresholds, table_name, region, sns_topic_arn=None):
    """Compare metrics against thresholds, log anomalies, and optionally send SNS notifications."""
    sns = boto3.client("sns", region_name=region) if sns_topic_arn else None   # Create SNS client if topic ARN is provided

    for metric, value in metrics.items():
        threshold = thresholds.get(metric, 80)
        if value > threshold:
            message = (
                f"ANOMALY: table={table_name} region={region} metric={metric} "
                f"value={value} threshold={threshold} status=EXCEEDED"
            )
            logging.warning(message)

            if sns:         # If SNS client is created
                try:
                    sns.publish(             # Publishes a message to an SNS topic
                        TopicArn=sns_topic_arn,        # The ARN of the SNS topic
                        Subject=f"DynamoDB Anomaly Detected: {table_name}",
                        Message=message
                    )
                    logging.info(f"SNS notification sent for {metric} anomaly.")
                except Exception as e:
                    logging.error(f"Failed to publish SNS message: {e}")
        else:
            logging.info(
                f"OK: table={table_name} region={region} metric={metric} "
                f"value={value} threshold={threshold} status=WITHIN_LIMIT"
            )


# ---------------------------
# 4. Main Program
# ---------------------------
# if __name__ == "__main__":
#     # CLI arguments for flexibility
#     parser = argparse.ArgumentParser(description="Monitor DynamoDB metrics")
#     parser.add_argument("--table", required=True, help="DynamoDB table name to monitor")
#     parser.add_argument("--region", default="us-east-1", help="AWS region of the table")
#     args = parser.parse_args()

#     # Thresholds (still simple, can be extended later)
#     thresholds = {
#         "ConsumedReadCapacityUnits": 80,
#         "ConsumedWriteCapacityUnits": 80
#     }

#     # Run monitoring
#     metrics = fetch_dynamodb_metrics(args.table, args.region)
#     check_thresholds(metrics, thresholds, args.table, args.region)
#     print(f"Monitoring complete for {args.table}. Check logs/anomaly.log for anomalies.")


# ---------------------------
# 4. Main Program
# ---------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Monitor DynamoDB metrics")
    parser.add_argument("--table", required=True, help="DynamoDB table name to monitor")
    parser.add_argument("--region", default="us-east-1", help="AWS region of the table")
    parser.add_argument("--sns-topic-arn", help="SNS topic ARN for anomaly notifications")
    parser.add_argument("--test-mode", action="store_true", help="Use hardcoded values for testing anomalies")
    args = parser.parse_args()

    thresholds = {
        "ConsumedReadCapacityUnits": 80,
        "ConsumedWriteCapacityUnits": 80
    }

    if args.test_mode:
        # Hardcoded test values
        metrics = {
            "ConsumedReadCapacityUnits": 90,   # Will trigger anomaly
            "ConsumedWriteCapacityUnits": 20   # Will log OK
        }
        logging.info("Running in TEST MODE with hardcoded metrics.")
    else:
        # Real CloudWatch metrics

        metrics = fetch_dynamodb_metrics(args.table, args.region)

    check_thresholds(metrics, thresholds, args.table, args.region, args.sns_topic_arn)
    print(f"Monitoring complete for {args.table}. Check logs/anomaly.log for anomalies.")