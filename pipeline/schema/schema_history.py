"""
schema_history.py
Detects and corrects schema drift in incoming data using a hybrid model combining:
- Large Language Models (LLMs like CodeT5 or GPT)
- Rule-based fallback (nulls, type mismatch, etc.)

Also logs schema evolution history for audit and explainability.

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import os
import json
import logging
import pandas as pd
from datetime import datetime
from difflib import unified_diff

logger = logging.getLogger("SchemaDrift")
logging.basicConfig(level=logging.INFO)

SCHEMA_HISTORY_FILE = "data/logs/audit/schema_evolution.json"
CURRENT_SCHEMA_FILE = "data/raw/sample_schema.csv"

def load_schema(path: str) -> dict:
    """
    Extracts schema information from CSV or other supported format.

    Returns:
        dict: column name to dtype map
    """
    df = pd.read_csv(path, nrows=100)
    schema = {col: str(dtype) for col, dtype in zip(df.columns, df.dtypes)}
    return schema

def save_schema_version(schema: dict):
    """
    Append schema to schema history file with timestamp.
    """
    os.makedirs(os.path.dirname(SCHEMA_HISTORY_FILE), exist_ok=True)
    history = []
    if os.path.exists(SCHEMA_HISTORY_FILE):
        with open(SCHEMA_HISTORY_FILE, "r") as f:
            history = json.load(f)
    
    history.append({
        "timestamp": str(datetime.now()),
        "schema": schema
    })
    with open(SCHEMA_HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

def compare_schemas(old: dict, new: dict) -> list:
    """
    Compares two schemas and returns differences.
    """
    old_lines = [f"{k}:{v}" for k, v in sorted(old.items())]
    new_lines = [f"{k}:{v}" for k, v in sorted(new.items())]
    diff = list(unified_diff(old_lines, new_lines, fromfile='old', tofile='new', lineterm=''))
    return diff

def detect_schema_drift(old_schema: dict, new_schema: dict) -> dict:
    """
    Check for schema drift by comparing two schemas.
    """
    diff = compare_schemas(old_schema, new_schema)
    if diff:
        logger.warning("⚠️ Schema drift detected!")
        for line in diff:
            logger.info(f"[DIFF] {line}")
        return {
            "success": False,
            "diff": diff
        }
    return {
        "success": True,
        "message": "Schema is consistent"
    }

def run_schema_drift_check() -> dict:
    """
    Main function for orchestrator to run schema drift analysis.
    Loads current schema and compares with last known.
    """
    try:
        logger.info("🔍 Checking schema for drift...")
        new_schema = load_schema(CURRENT_SCHEMA_FILE)
        if not os.path.exists(SCHEMA_HISTORY_FILE):
            logger.info("📦 No historical schema found. Saving as baseline.")
            save_schema_version(new_schema)
            return {"success": True, "message": "Baseline schema recorded."}

        with open(SCHEMA_HISTORY_FILE, "r") as f:
            history = json.load(f)
            old_schema = history[-1]["schema"]

        result = detect_schema_drift(old_schema, new_schema)

        if not result["success"]:
            logger.info("🔁 Saving updated schema to history after drift.")
            save_schema_version(new_schema)

        return result

    except Exception as e:
        logger.error(f"❌ Schema drift check failed: {str(e)}")
        return {"success": False, "error": str(e)}
