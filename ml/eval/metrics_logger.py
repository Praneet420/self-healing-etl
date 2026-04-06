"""
metrics_logger.py
Logs training and evaluation metrics from ML models.

Functions:
- Log to local file (JSON)
- Tag experiments for reproducibility
- Supports use in MLflow or standalone mode

Author: Praneet Patnaik
"""

import os
import json
from datetime import datetime

LOG_PATH = "data/logs/dev/experiment_metrics.json"

def log_metrics(experiment_name, model_type, metrics_dict, tags=None):
    """
    Logs an experiment's performance and metadata.

    Args:
        experiment_name (str): Unique name for the experiment
        model_type (str): e.g., "IsolationForest", "LSTM", "PPO"
        metrics_dict (dict): e.g., {"accuracy": 0.91, "f1": 0.87}
        tags (dict): Optional metadata e.g., {"dataset": "NYC Taxi", "version": "v1.0"}
    """
    entry = {
        "timestamp": datetime.now().isoformat(),
        "experiment": experiment_name,
        "model_type": model_type,
        "metrics": metrics_dict,
        "tags": tags or {}
    }

    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, "r") as f:
            logs = json.load(f)
    else:
        logs = []

    logs.append(entry)

    with open(LOG_PATH, "w") as f:
        json.dump(logs, f, indent=2)

    print(f"📊 Metrics for '{experiment_name}' logged to {LOG_PATH}")

def fetch_logs():
    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, "r") as f:
            return json.load(f)
    return []

def summarize_latest(n=3):
    logs = fetch_logs()
    return logs[-n:]
