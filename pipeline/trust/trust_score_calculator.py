"""
trust_score_calculator.py
Calculates a composite trust score for each ETL run based on:
- Data quality (nulls, duplicates, outliers)
- Anomaly detection results
- Schema stability
- Policy compliance status

Score is used to inform fallback logic, compliance alerts, and reporting.

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import pandas as pd
import numpy as np
import logging
from sklearn.preprocessing import MinMaxScaler

logger = logging.getLogger("TrustScore")
logging.basicConfig(level=logging.INFO)

def score_data_quality(df: pd.DataFrame) -> float:
    """
    Score based on null values, duplicate rows, and constant columns.
    """
    total_cells = df.shape[0] * df.shape[1]
    nulls = df.isnull().sum().sum()
    duplicates = df.duplicated().sum()
    constant_cols = sum(df.nunique() <= 1)

    null_score = 1 - (nulls / total_cells)
    dup_score = 1 - (duplicates / df.shape[0])
    const_score = 1 - (constant_cols / df.shape[1])

    quality = np.mean([null_score, dup_score, const_score])
    return round(quality * 100, 2)

def score_anomalies(anomaly_results: dict) -> float:
    """
    Score based on presence and volume of anomalies.
    """
    if not anomaly_results or "total" not in anomaly_results:
        return 100.0
    total = anomaly_results.get("total", 0)
    penalty = min(total / 10, 1.0)  # Cap penalty at 1.0
    return round((1 - penalty) * 100, 2)

def score_schema_stability(drift_detected: bool) -> float:
    """
    If schema drift detected, apply penalty.
    """
    return 80.0 if drift_detected else 100.0

def score_compliance(compliance_passed: bool) -> float:
    """
    If compliance check failed, apply penalty.
    """
    return 70.0 if not compliance_passed else 100.0

def calculate_trust_score(
    df: pd.DataFrame = None,
    anomaly_results: dict = None,
    schema_drift: bool = False,
    compliance_passed: bool = True
) -> float:
    """
    Combines all sub-scores into final trust score.
    """
    logger.info("🔐 Calculating pipeline trust score...")

    if df is None:
        # Try different data files as fallback
        try:
            df = pd.read_csv("data/raw/sample_data.csv")
        except:
            try:
                df = pd.read_csv("data/raw/sample_tabular.csv")
            except:
                # Create minimal sample data if no files exist
                df = pd.DataFrame({
                    'col1': [1, 2, 3, 4, 5],
                    'col2': [10, 20, 30, 40, 50],
                    'col3': ['A', 'B', 'C', 'D', 'E']
                })

    quality = score_data_quality(df)
    anomaly_score = score_anomalies(anomaly_results)
    schema_score = score_schema_stability(schema_drift)
    compliance_score = score_compliance(compliance_passed)

    weights = {
        "data_quality": 0.3,
        "anomaly": 0.3,
        "schema": 0.2,
        "compliance": 0.2
    }

    final_score = (
        quality * weights["data_quality"] +
        anomaly_score * weights["anomaly"] +
        schema_score * weights["schema"] +
        compliance_score * weights["compliance"]
    )

    logger.info(f"📊 Trust Score Breakdown → Quality: {quality}, Anomaly: {anomaly_score}, Schema: {schema_score}, Compliance: {compliance_score}")
    logger.info(f"✅ Final Trust Score: {round(final_score, 2)} / 100")
    return round(final_score, 2)
