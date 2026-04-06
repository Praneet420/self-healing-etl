"""
parse_cicids2017_to_csv.py
Enhanced parser for CICIDS2017 dataset to support CSV and PCAP processing.

- Flexible loading for varied file structures
- PCAP parsing support using CICFlowMeter
- Splits data into tabular and time-series formats for downstream ML models

Author: Praneet Patnaik
"""

import os
import pandas as pd
import numpy as np
import glob
import subprocess
from tqdm import tqdm

# === Configuration ===
RAW_DIRS = [
    "data/raw/MachineLearningCVE",
    "data/raw/GeneratedLabelledFlows/TrafficLabelling"
]

PROCESSED_DIR = "data/processed/"
TABULAR_OUTPUT = os.path.join(PROCESSED_DIR, "anomaly_tabular.csv")
TIMESERIES_OUTPUT = os.path.join(PROCESSED_DIR, "anomaly_timeseries.csv")

PCAP_CONVERTED_DIR = os.path.join("data/raw", "pcap_converted/")
SUPPORTED_EXTENSIONS = (".csv", ".pcap")

REQUIRED_LABEL = "Label"
DROP_COLS = ["Flow ID", "Source IP", "Destination IP", "Label"]
TIME_COLUMN = "Timestamp"


# === PCAP Conversion ===
def convert_pcap_to_csv(pcap_file, output_dir=PCAP_CONVERTED_DIR):
    """Converts a PCAP file to CSV using CICFlowMeter."""
    os.makedirs(output_dir, exist_ok=True)
    command = [
        "java", "-jar", "CICFlowMeter.jar",
        "-f", pcap_file,
        "-d", output_dir
    ]
    try:
        print(f"🔁 Converting {os.path.basename(pcap_file)} with CICFlowMeter...")
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error converting {pcap_file}: {e}")


# === CSV Loading ===
def load_csv(file_path):
    """Load CSV and ensure 'Label' column is normalized."""
    try:
        # Attempt with UTF-8, fallback to latin1 if fails
        try:
            df = pd.read_csv(file_path, low_memory=False)
        except UnicodeDecodeError:
            df = pd.read_csv(file_path, low_memory=False, encoding='latin1')

        # Normalize column names (strip + lowercase)
        df.columns = [col.strip().lower() for col in df.columns]

        if 'label' in df.columns:
            df.rename(columns={'label': 'Label'}, inplace=True)
            print(f"✅ Loaded: {os.path.basename(file_path)} → shape={df.shape}")
            return df
        else:
            print(f"⚠️ Skipping file (no 'Label'): {file_path}")
            return None
    except Exception as e:
        print(f"❌ Failed to load {file_path}: {e}")
        return None



# === Load All Files ===
def load_all_cicids_files():
    all_dataframes = []
    for base_dir in RAW_DIRS:
        files = glob.glob(os.path.join(base_dir, "**/*"), recursive=True)
        for file_path in tqdm(files, desc=f"🔍 Processing files in {base_dir}"):
            if file_path.endswith(".pcap"):
                convert_pcap_to_csv(file_path)

            if file_path.endswith(".csv"):
                df = load_csv(file_path)
                if df is not None:
                    all_dataframes.append(df)

    if not all_dataframes:
        raise ValueError("❌ No valid CSV files with labels were found.")
    
    combined_df = pd.concat(all_dataframes, ignore_index=True)
    print(f"🔢 Total combined shape: {combined_df.shape}")
    return combined_df


# === Preprocessing + Saving ===
def split_and_save(df: pd.DataFrame) -> None:
    """
    Splits cleaned CICIDS2017 dataframe into:
    - Tabular anomaly detection dataset
    - Time-series anomaly dataset

    Saves both to disk in CSV format.

    Assumptions:
    - The 'Label' column is present and normalized
    - BENIGN → 0, others → 1 for binary classification
    """
    # Step 1: Normalize column names (strip whitespace, avoid duplicates)
    df.columns = [col.strip() for col in df.columns]
    df = df.loc[:, ~df.columns.duplicated()].copy()

    # Step 2: Basic clean-up
    df = df.dropna(axis=1, how='all')                     # Drop columns with all NaNs
    df = df.replace([np.inf, -np.inf], np.nan)            # Replace inf with NaN
    df = df.dropna()                                      # Drop rows with NaNs

    # Step 3: Validate and create binary labels
    if "Label" not in df.columns:
        raise ValueError("❌ 'Label' column not found after cleaning.")

    df["label"] = np.where(df["Label"].str.upper() == "BENIGN", 0, 1)

    # Step 4: Create tabular dataset (drop IPs, flow ID, label text)
    tabular_df = df.drop(columns=DROP_COLS, errors='ignore')

    # Step 5: Create time-series dataset (drop label-based columns)
    timeseries_df = df.drop(columns=["Label", "label"], errors='ignore')

    # Step 6: Save both
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    tabular_df.to_csv(TABULAR_OUTPUT, index=False)
    timeseries_df.to_csv(TIMESERIES_OUTPUT, index=False)

    # Step 7: Print confirmation
    print(f"✅ Tabular saved: {TABULAR_OUTPUT} → shape={tabular_df.shape}")
    print(f"✅ Time-Series saved: {TIMESERIES_OUTPUT} → shape={timeseries_df.shape}")



# === Entry Point ===
def main():
    df = load_all_cicids_files()
    split_and_save(df)


if __name__ == "__main__":
    main()
