"""
fetch_nyc_taxi.py
Downloads a sample chunk of the NYC Yellow Taxi dataset to test schema drift and time-based anomaly detection.

Author: Praneet Patnaik
"""

import pandas as pd
import os

def fetch_nyc_taxi(output_path="data/raw/nyc_taxi_sample.csv", rows=1000):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    url = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/yellow_tripdata_2021-07.csv.gz"
    df = pd.read_csv(url, compression="gzip", nrows=rows)
    df.to_csv(output_path, index=False)
    print(f"✅ NYC Taxi sample saved to {output_path}")

if __name__ == "__main__":
    fetch_nyc_taxi()
