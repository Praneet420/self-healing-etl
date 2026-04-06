"""
kafka_pipeline.py
Simulates Kafka-based streaming ingestion for ETL input.

This script generates JSON lines that mimic real-time sensor/transaction data
with random values and statuses, and appends them to a local file.

Author: Praneet Patnaik
"""

import time
import random
from datetime import datetime
import json
import os

def simulate_kafka_stream(output_file="data/raw/kafka_stream.jsonl", interval=1.0, num_records=10):
    """
    Simulate streaming JSONL events to mimic Kafka topic ingestion.

    Args:
        output_file (str): Path where simulated stream data is written.
        interval (float): Delay between messages (seconds).
        num_records (int): Number of records to emit.
    """
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    print("📡 Kafka stream simulation started...")
    with open(output_file, "a") as f:
        for i in range(num_records):
            data = {
                "timestamp": datetime.utcnow().isoformat(),
                "value": round(random.uniform(20, 100), 2),
                "status": random.choice(["ok", "drift", "anomaly"])
            }
            f.write(json.dumps(data) + "\n")
            print("Sent:", data)
            time.sleep(interval)

if __name__ == "__main__":
    simulate_kafka_stream()
