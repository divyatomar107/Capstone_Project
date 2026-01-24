import csv                          # csv → reads data from CSV files.
import json                      # json → converts Python dictionaries into JSON strings.
from datetime import datetime   # datetime → generates timestamps for events.
from kafka import KafkaProducer    #  KafkaProducer → connects to Kafka and sends messages.
from kafka.admin import KafkaAdminClient, NewTopic    # creates topics programmatically.
from kafka.errors import TopicAlreadyExistsError     # handles the case where topics already exist.

# -------------------------------
# 1. Ensure Topics Exist
# -------------------------------
def ensure_topics(topics):
    admin_client = KafkaAdminClient(bootstrap_servers="localhost:9092")   # Connect to Kafka broker.
    new_topics = [NewTopic(name=t, num_partitions=1, replication_factor=1) for t in topics]
    try:
        admin_client.create_topics(new_topics)
        print(f"✅ Topics created: {topics}")
    except TopicAlreadyExistsError:
        print(f"ℹ️ Topics already exist: {topics}")
    finally:
        admin_client.close()   # Close the admin client connection to free resources.

# -------------------------------
# 2. Start Producer
# -------------------------------
def start_producer():
    producer = KafkaProducer(
        bootstrap_servers="localhost:9092",
        value_serializer=lambda v: json.dumps(v).encode("utf-8")   # Serialize dict to JSON string and encode to bytes.
    )

    # -------------------------------
    # Real-Time Order Transactions
    # -------------------------------
    orders = [
        {"event_type": "order_created", "order_id": 1001, "amount": 249.99, "region": "East"},
        {"event_type": "order_updated", "order_id": 1002, "amount": 399.50, "region": "West"},
        {"event_type": "order_created", "order_id": 1003, "amount": 120.00, "region": "South"},
        {"event_type": "order_created", "order_id": 1004, "amount": 352.15, "region": "North"}
    ]

    for order in orders:
        order["timestamp"] = datetime.utcnow().isoformat()
        producer.send("orders", order)     # Send order event to 'orders' topic.
        print("📤 Sent Order Event:", order)

    # -------------------------------
    # ETL Output from CSV
    # -------------------------------
    try:
        with open("../analytics/sales_cleaned.csv", mode="r") as file:
            reader = csv.DictReader(file)    # Read CSV as dictionary
            for row in reader:
                row["timestamp"] = datetime.utcnow().isoformat()
                producer.send("sales_summary", row)
                print("📤 Sent Sales Summary:", row)
    except FileNotFoundError:
        print("⚠️ sales_summary.csv not found. Skipping ETL output.")

    producer.flush()    # Ensure all messages are sent
    print("✅ All messages delivered.")

# -------------------------------
# 3. Run Everything
# -------------------------------
if __name__ == "__main__":
    topics = ["orders", "sales_summary"]
    ensure_topics(topics)
    start_producer()