"""
generate_eda_schema_profile.py
Interactive EDA notebook generator for schema profile exploration.

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os

# File paths
PROFILE_CSV = "data/processed/schema_profile_dataset.csv"
OUT_NOTEBOOK = "notebooks/schema_profile_eda.html"

def generate_eda():
    print("🔍 Loading schema profile...")
    df = pd.read_csv(PROFILE_CSV)

    if df.empty:
        print("❌ Schema profile dataset is empty.")
        return

    print(f"✅ Loaded {len(df)} rows and {df.shape[1]} columns.")

    # Visualizations
    os.makedirs("notebooks", exist_ok=True)

    plt.figure(figsize=(10, 6))
    sns.barplot(data=df.sort_values("null_ratio", ascending=False), x="null_ratio", y="column_name")
    plt.title("🔎 Null Ratio per Column")
    plt.tight_layout()
    plt.savefig("notebooks/null_ratio_plot.png")
    print("📊 Saved: notebooks/null_ratio_plot.png")

    plt.figure(figsize=(10, 6))
    sns.barplot(data=df.sort_values("unique_ratio", ascending=False), x="unique_ratio", y="column_name")
    plt.title("📌 Unique Ratio per Column")
    plt.tight_layout()
    plt.savefig("notebooks/unique_ratio_plot.png")
    print("📊 Saved: notebooks/unique_ratio_plot.png")

    plt.figure(figsize=(10, 6))
    sns.barplot(data=df.sort_values("avg_len", ascending=False), x="avg_len", y="column_name")
    plt.title("✏️ Average Length of Values per Column")
    plt.tight_layout()
    plt.savefig("notebooks/avg_len_plot.png")
    print("📊 Saved: notebooks/avg_len_plot.png")

    drift_summary = df["drifted"].value_counts().to_dict()
    print(f"📈 Drift Summary: {drift_summary}")

if __name__ == "__main__":
    generate_eda()
