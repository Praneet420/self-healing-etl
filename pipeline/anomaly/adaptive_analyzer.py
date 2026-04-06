# """
# adaptive_analyzer.py
# Multimodal Anomaly Detection Engine for Self-Healing ETL

# Uses ensemble strategies combining:
# - Isolation Forest (tabular anomaly detection)
# - LSTM Autoencoder (time series prediction)
# - Prophet (trend forecasting)
# - Mahalanobis distance (log anomaly detection)

# Author: Praneet Patnaik
# SRH Hochschule Heidelberg
# """

# import pandas as pd
# import numpy as np
# import logging
# from datetime import datetime
# from sklearn.ensemble import IsolationForest
# from sklearn.preprocessing import StandardScaler
# from pyod.models.ocsvm import OCSVM
# from statsmodels.tsa.stattools import adfuller
# from prophet import Prophet


# # For deep learning time series anomaly detection
# from keras.models import load_model

# logger = logging.getLogger("AnomalyDetection")
# logging.basicConfig(level=logging.INFO)


# def detect_tabular_anomalies(df: pd.DataFrame, contamination: float = 0.05) -> dict:
#     """
#     Detect anomalies in tabular data using Isolation Forest and One-Class SVM.
#     """
#     logger.info("🔍 Running tabular anomaly detection...")
#     try:
#         scaler = StandardScaler()
#         scaled_data = scaler.fit_transform(df.select_dtypes(include=np.number))

#         iso_model = IsolationForest(contamination=contamination, random_state=42)
#         iso_preds = iso_model.fit_predict(scaled_data)

#         ocsvm_model = OCSVM()
#         ocsvm_model.fit(scaled_data)
#         ocsvm_preds = ocsvm_model.predict(scaled_data)

#         ensemble_preds = (iso_preds == -1) | (ocsvm_preds == 1)
#         anomaly_count = np.sum(ensemble_preds)

#         logger.info(f"Detected {anomaly_count} tabular anomalies.")
#         return {"detected": anomaly_count > 0, "count": anomaly_count}
#     except Exception as e:
#         logger.error(f"Error in tabular anomaly detection: {str(e)}")
#         return {"detected": False, "error": str(e)}


# def detect_time_series_anomalies(ts: pd.DataFrame, date_col: str, value_col: str) -> dict:
#     """
#     Uses Prophet model for time-series forecasting and anomaly detection.
#     """
#     logger.info("📈 Running time series anomaly detection...")
#     try:
#         ts = ts[[date_col, value_col]].rename(columns={date_col: "ds", value_col: "y"})
#         model = Prophet(daily_seasonality=True)
#         model.fit(ts)
#         future = model.make_future_dataframe(periods=7)
#         forecast = model.predict(future)

#         actual = ts["y"].values
#         predicted = forecast["yhat"][:len(actual)].values
#         error = np.abs(actual - predicted)

#         threshold = np.percentile(error, 90)
#         anomalies = error > threshold
#         count = np.sum(anomalies)

#         logger.info(f"Detected {count} time series anomalies.")
#         return {"detected": count > 0, "count": count}
#     except Exception as e:
#         logger.error(f"Error in time series anomaly detection: {str(e)}")
#         return {"detected": False, "error": str(e)}


# def detect_log_anomalies(log_matrix: np.ndarray) -> dict:
#     """
#     Basic Mahalanobis distance anomaly detection for execution log patterns.
#     """
#     logger.info("📜 Running log anomaly detection...")
#     try:
#         mean = np.mean(log_matrix, axis=0)
#         cov = np.cov(log_matrix.T)
#         inv_cov = np.linalg.inv(cov)

#         distances = []
#         for i in range(log_matrix.shape[0]):
#             diff = log_matrix[i] - mean
#             dist = np.dot(np.dot(diff.T, inv_cov), diff)
#             distances.append(dist)

#         threshold = np.percentile(distances, 95)
#         anomalies = np.array(distances) > threshold
#         count = np.sum(anomalies)

#         logger.info(f"Detected {count} execution log anomalies.")
#         return {"detected": count > 0, "count": count}
#     except Exception as e:
#         logger.error(f"Error in log anomaly detection: {str(e)}")
#         return {"detected": False, "error": str(e)}


# def run_anomaly_detection():
#     """
#     Central interface for orchestrator to call anomaly detection module.
#     Combines tabular, time series, and execution log checks.
#     """
#     logger.info("🧠 Executing adaptive anomaly detection engine...")

#     try:
#         # Load example data (in actual use, replace with live inputs)
#         df = pd.read_csv("data/raw/sample_tabular.csv")
#         ts = pd.read_csv("data/raw/sample_timeseries.csv")
#         log = np.load("data/raw/log_matrix.npy")

#         results = {
#             "tabular": detect_tabular_anomalies(df),
#             "timeseries": detect_time_series_anomalies(ts, "timestamp", "metric"),
#             "log": detect_log_anomalies(log)
#         }

#         total = sum([res["count"] for res in results.values() if "count" in res])
#         any_detected = any(res["detected"] for res in results.values())

#         logger.info(f"✅ Adaptive anomaly summary: {total} anomalies detected.")
#         return {
#             "detected": any_detected,
#             "total": total,
#             "details": results
#         }

#     except Exception as e:
#         logger.exception("❌ Failed to complete anomaly detection.")
#         return {"detected": False, "error": str(e)}






"""
adaptive_analyzer.py
Multimodal Anomaly Detection Engine for Self-Healing ETL

Uses ensemble strategies combining:
- Isolation Forest (tabular anomaly detection)
- LSTM Autoencoder (time–series prediction)
- Prophet (trend forecasting)
- Mahalanobis distance (log anomaly detection)

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

from pathlib import Path
from datetime import datetime
import logging
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from pyod.models.ocsvm import OCSVM
from prophet import Prophet
# Deep-learning model (optional)
from keras.models import load_model  # noqa: F401

logger = logging.getLogger("AnomalyDetection")
logging.basicConfig(level=logging.INFO)

# ────────────────────────────────────────────────────────────────
# Helper stubs ─ so the first demo run never fails
# ────────────────────────────────────────────────────────────────
RAW = Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)

# Minimal CSVs if the user hasn’t provided real data yet
for f_name, content in {
    "sample_tabular.csv": "a,b,c,label\n1,2,3,0\n2,4,6,0\n100,5,5,1\n",
    "sample_timeseries.csv": "timestamp,metric\n2024-01-01,0.1\n2024-01-02,0.15\n2024-01-03,0.2\n",
}.items():
    (RAW / f_name).write_text(content, encoding="utf8") if not (RAW / f_name).exists() else None
# A tiny fake log matrix
log_file = RAW / "log_matrix.npy"
if not log_file.exists():
    np.save(log_file, np.random.rand(4, 3))

# ────────────────────────────────────────────────────────────────
def detect_tabular_anomalies(df: pd.DataFrame, contamination: float = 0.05) -> dict:
    """IsolationForest + OCSVM ensemble for tabular data."""
    logger.info("🔍 Running tabular anomaly detection…")
    try:
        scaler = StandardScaler()
        scaled = scaler.fit_transform(df.select_dtypes(include=np.number))

        iso = IsolationForest(contamination=contamination, random_state=42)
        iso_preds = iso.fit_predict(scaled)

        ocsvm = OCSVM()
        ocsvm.fit(scaled)
        svm_preds = ocsvm.predict(scaled)

        ensemble = (iso_preds == -1) | (svm_preds == 1)
        cnt = int(np.sum(ensemble))
        logger.info("Detected %s tabular anomalies.", cnt)
        return {"detected": cnt > 0, "count": cnt}
    except Exception as err:  # noqa: BLE001
        logger.error("Tabular anomaly error: %s", err)
        return {"detected": False, "error": str(err)}


def detect_time_series_anomalies(ts: pd.DataFrame, date_col: str, value_col: str) -> dict:
    """Prophet residual-error rule-of-thumb."""
    logger.info("📈 Running time-series anomaly detection…")
    try:
        ts = ts[[date_col, value_col]].rename(columns={date_col: "ds", value_col: "y"})
        m = Prophet(daily_seasonality=True)
        m.fit(ts)
        future = m.make_future_dataframe(periods=3)
        fcst = m.predict(future)

        err = np.abs(ts["y"].values - fcst["yhat"][: len(ts)].values)
        thresh = np.percentile(err, 90)
        mask = err > thresh
        cnt = int(np.sum(mask))
        logger.info("Detected %s time-series anomalies.", cnt)
        return {"detected": cnt > 0, "count": cnt}
    except Exception as err:  # noqa: BLE001
        logger.error("Time-series anomaly error: %s", err)
        return {"detected": False, "error": str(err)}


def detect_log_anomalies(mat: np.ndarray) -> dict:
    """Simple Mahalanobis distance check on log embedding matrix."""
    logger.info("📜 Running log anomaly detection…")
    try:
        mean, cov = mat.mean(axis=0), np.cov(mat.T)
        inv_cov = np.linalg.inv(cov)

        dists = [((row - mean) @ inv_cov @ (row - mean).T) for row in mat]
        thresh = np.percentile(dists, 95)
        mask = np.array(dists) > thresh
        cnt = int(mask.sum())
        logger.info("Detected %s execution-log anomalies.", cnt)
        return {"detected": cnt > 0, "count": cnt}
    except Exception as err:  # noqa: BLE001
        logger.error("Log anomaly error: %s", err)
        return {"detected": False, "error": str(err)}


def run_anomaly_detection() -> dict:
    """Entry-point for orchestrator."""
    logger.info("🧠 Executing adaptive anomaly detection engine…")
    try:
        tab = pd.read_csv(RAW / "sample_tabular.csv")
        ts = pd.read_csv(RAW / "sample_timeseries.csv")
        log = np.load(RAW / "log_matrix.npy")

        res = {
            "tabular": detect_tabular_anomalies(tab),
            "timeseries": detect_time_series_anomalies(ts, "timestamp", "metric"),
            "log": detect_log_anomalies(log),
        }
        total = sum(r.get("count", 0) for r in res.values())
        any_ = any(r["detected"] for r in res.values())
        logger.info("✅ Adaptive anomaly summary: %s anomalies detected.", total)
        return {"detected": any_, "total": total, "details": res}

    except Exception as err:  # noqa: BLE001
        logger.exception("❌ Failed to complete anomaly detection.")
        return {"detected": False, "error": str(err)}
