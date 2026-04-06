"""
experiment_tagger.py
Automatically logs and tags ETL pipeline experiments using:
- Timestamp
- Configuration hashes
- Trigger status (manual / scheduled / fallback)
- MLflow-compatible tagging structure

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import os
import json
import hashlib
import logging
from datetime import datetime

logger = logging.getLogger("ExperimentTagger")
logging.basicConfig(level=logging.INFO)

TAG_LOG_FILE = "data/logs/audit/experiment_tags.json"

def hash_config(config_dict: dict) -> str:
    """
    Create a SHA-256 hash from a configuration dictionary.
    Useful for identifying unique pipeline setups.
    """
    encoded = json.dumps(config_dict, sort_keys=True).encode()
    return hashlib.sha256(encoded).hexdigest()

def tag_experiment(
    status: str = "complete",
    mode: str = "local",
    trigger: str = "manual",
    config: dict = None,
    output: str = "data/processed/compliant_output.csv"
):
    """
    Creates a tagged experiment log and appends it to the experiment record file.
    """
    logger.info("📝 Tagging current pipeline experiment...")

    if config is None:
        # Optional: load default config from disk
        config = {
            "schema_drift": True,
            "anomaly": True,
            "rl": True,
            "compliance": True
        }

    experiment_id = hash_config(config)[:10]
    entry = {
        "experiment_id": experiment_id,
        "timestamp": str(datetime.now()),
        "mode": mode,
        "trigger": trigger,
        "status": status,
        "config_hash": hash_config(config),
        "output_file": output
    }

    os.makedirs(os.path.dirname(TAG_LOG_FILE), exist_ok=True)
    history = []
    if os.path.exists(TAG_LOG_FILE):
        with open(TAG_LOG_FILE, "r") as f:
            history = json.load(f)

    history.append(entry)
    with open(TAG_LOG_FILE, "w") as f:
        json.dump(history, f, indent=2)

    logger.info(f"✅ Experiment tagged → ID: {experiment_id}")
    return experiment_id
