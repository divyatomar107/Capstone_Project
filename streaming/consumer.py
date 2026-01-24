from kafka import KafkaConsumer
import json
import csv

# Connect to Kafka broker
consumer = KafkaConsumer(
    "orders", "sales_summary",
    bootstrap_servers="localhost:9092",   # Kafka broker address
    auto_offset_reset="earliest",        # start reading at the beginning of the topic
    group_id="etl-consumer1",       # - Assigns this consumer to a group called etl-consumer
    value_deserializer=lambda v: json.loads(v.decode("utf-8"))   # Deserialize JSON messages, - decode("utf-8") → converts bytes into a string., - json.loads() → parses the JSON string into a Python dict.
)

print("📥 Listening for messages on 'orders' and 'sales_summary'...")

# Prepare CSV sink file
with open("../analytics/etl_output.csv", mode="w", newline="") as file:
    fieldnames = ["topic", "event_type", "order_id", "amount", "region",
                  "total_sales", "avg_sales", "timestamp"]  # Define CSV columns
    writer = csv.DictWriter(file, fieldnames=fieldnames)    # - DictWriter maps dictionary keys to these columns
    writer.writeheader()    # writes the header row once at the start.

    for message in consumer:
        data = message.value   # Extract message value (the actual data)
        row = {"topic": message.topic, "timestamp": data.get("timestamp")}  # Base row with topic and timestamp

        if message.topic == "orders":
            row.update({
                "event_type": data.get("event_type"),
                "order_id": data.get("order_id"),
                "amount": data.get("amount"),
                "region": data.get("region")
            })
        elif message.topic == "sales_summary":
            row.update({
                "region": data.get("Region"),
                "total_sales": data.get("Total_sales"),
                "avg_sales": data.get("Avg_sales")
            })

        writer.writerow(row)    # Write the row to CSV
        file.flush()  # ensure data is written immediately
        print(f"✅ Written to CSV: {row}")