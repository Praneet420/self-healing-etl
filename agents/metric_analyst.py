"""
metric_analyst.py
Analyzes ML pipeline metrics including:
- Trust score trends
- Anomaly rate deltas
- Evaluation report generation

Author: Praneet Patnaik
"""

import logging
import json
import pandas as pd
import os

TRUST_LOG = "data/logs/dev/trust_scores.json"
logger = logging.getLogger("MetricAnalyst")
logging.basicConfig(level=logging.INFO)

def load_trust_data():
    if os.path.exists(TRUST_LOG):
        with open(TRUST_LOG, "r") as f:
            return pd.DataFrame(json.load(f))
    return pd.DataFrame()

def compute_drift_statistics(df):
    if df.empty:
        return "No trust data available."

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    delta = df["score"].iloc[-1] - df["score"].iloc[0]
    return f"📊 Trust score changed by {round(delta, 2)} points from {df['timestamp'].iloc[0]} to {df['timestamp'].iloc[-1]}."

def generate_report():
    logger.info("📈 Generating metric report...")
    df = load_trust_data()
    return compute_drift_statistics(df)
