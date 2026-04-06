"""
fetch_gdelt.py
Downloads a sample of the GDELT Global Events dataset to test streaming, text analysis, and LLM summarization.

Author: Praneet Patnaik
"""

import pandas as pd
import os

def fetch_gdelt(output_path="data/raw/gdelt_events_sample.csv", rows=1000):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    url = "http://data.gdeltproject.org/events/20240101.export.CSV.zip"
    df = pd.read_csv(url, compression="zip", nrows=rows, header=None)
    df.to_csv(output_path, index=False)
    print(f"✅ GDELT sample saved to {output_path}")

if __name__ == "__main__":
    fetch_gdelt()
