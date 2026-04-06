"""
nifi_pipeline.py
Simulates NiFi-style batch ingestion by polling a raw data directory and
moving files into the processed directory with timestamped naming.

This is ideal for testing ingestion reliability, schema consistency, or fault injection recovery.

Author: Praneet Patnaik
"""

import os
import shutil
from datetime import datetime

RAW_DIR = "data/raw/"
PROCESSED_DIR = "data/processed/"

def simulate_nifi_batch():
    """
    Simulate a batch ingestion event from a staging folder to the processed directory.
    Automatically renames files using a timestamp prefix.
    """
    print("🗂️ Simulating NiFi batch transfer...")
    
    if not os.path.exists(RAW_DIR):
        print(f"❌ RAW_DIR not found: {RAW_DIR}")
        return
    
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    
    files = os.listdir(RAW_DIR)
    if not files:
        print("📭 No files to move. RAW_DIR is empty.")
        return

    for fname in files:
        src = os.path.join(RAW_DIR, fname)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        dst = os.path.join(PROCESSED_DIR, f"nifi_{timestamp}_{fname}")
        shutil.copy(src, dst)
        print(f"✅ Moved {fname} ➜ {dst}")

if __name__ == "__main__":
    simulate_nifi_batch()
