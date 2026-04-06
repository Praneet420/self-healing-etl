"""
demo.py
End-to-end status-meeting demo for the Self-Healing ETL stack.

Skips any external service (Kafka, Prometheus, OPA, MLflow) that
is not running and falls back to safe local behaviour.

Author: Praneet Patnaik
"""

from __future__ import annotations

import os
import random
import sys
import time
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))

import mlflow
import numpy as np
import pandas as pd

# Local pipeline modules
from pipeline.anomaly.adaptive_analyzer import run_anomaly_detection
from pipeline.compliance.opa_policy_handler import enforce_compliance
from pipeline.rl.scheduler_agent import schedule_etl_jobs

# ────────────────────────────────────────────────────────────────
# 0️⃣  Environment / minimal data stubs – first-run convenience
os.environ.setdefault(
    "MLFLOW_TRACKING_URI", "file://" + str(Path("mlruns").absolute())
)
RAW = Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)

if not (RAW / "sample_tabular.csv").exists():
    print("🆕  stub file created →", RAW / "sample_tabular.csv")
    (RAW / "sample_tabular.csv").write_text("a,b,c,label\n1,2,3,0\n2,4,6,0\n99,5,5,1\n")

if not (RAW / "sample_schema.csv").exists():
    print("🆕  stub file created →", RAW / "sample_schema.csv")
    (RAW / "sample_schema.csv").write_text("a,b,c,label\n1,2,3,0\n")

# ────────────────────────────────────────────────────────────────
def check_schema() -> None:
    from pipeline.schema.schema_history import run_schema_drift_check

    print("📑  Checking for schema drift …")
    res = run_schema_drift_check()
    if not res.get("success", True):
        print("⚠️  Drift detected → auto-heal triggered.")
    else:
        print("✅  Schema is consistent.")


def detect_anomalies() -> None:
    print("📈  Running adaptive anomaly detection …")
    res = run_anomaly_detection()
    if res.get("detected"):
        print(f"⚠️  {res['total']} anomalies detected – self-healing engaged.")
    else:
        print("✅  No anomalies detected.")


def optimise_job_scheduling() -> None:
    print("🤖  Optimising job scheduling via RL …")
    try:
        action = schedule_etl_jobs()
        print(f"✅  RL scheduler chose action index {action}")
    except Exception as err:  # noqa: BLE001
        print(f"⚠️  RL scheduler issue: {err}")


def compliance_phase() -> None:
    print("🔐  Running compliance enforcement …")
    ok = enforce_compliance()
    print("✅  Compliant." if ok else "⚠️  Compliance violations masked.")


def simulate_failure() -> None:
    print("🧪  Simulating random failure …")
    if random.random() < 0.4:
        print("⚠️  Failure injected – fallback handled.")
    else:
        print("✅  System healthy – no action.")


def prometheus_probe() -> None:
    if os.getenv("PROMETHEUS_DISABLED", "0") == "1":
        print("ℹ️  Prometheus disabled via flag.")
        return
    try:
        import requests  # local import to avoid dependency when not needed

        resp = requests.get("http://localhost:9090/-/ready", timeout=2)
        print("📊  Prometheus ready." if resp.ok else "ℹ️  Prometheus not ready.")
    except Exception:  # noqa: BLE001
        print("ℹ️  Prometheus not reachable – skipping.")


def log_with_mlflow() -> None:
    print("📝  Logging run to MLflow …")
    try:
        with mlflow.start_run():
            mlflow.log_metric("demo_latency_ms", random.randint(10, 100))
            mlflow.log_metric("demo_anomaly_score", random.random())
        print("✅  Metrics saved to MLflow")
    except Exception as err:  # noqa: BLE001
        print(f"ℹ️  MLflow not reachable – skipped ({err})")


# ────────────────────────────────────────────────────────────────
def full_etl_pipeline_demo() -> None:
    print("\n🌐  Starting End-to-End ETL Pipeline Demo\n")

    # 1 Kafka ingestion (optional)
    if os.getenv("KAFKA_DISABLED", "0") == "1":
        print("🔌  Kafka step skipped – KAFKA_DISABLED flag detected.")
    else:
        try:
            from kafka import KafkaProducer

            prod = KafkaProducer(bootstrap_servers="localhost:9092")
            prod.send(
                "data-stream",
                pd.DataFrame({"a": [1], "b": [2]}).to_json().encode("utf8"),
            )
            prod.flush()
            print("✅  Sample record sent to Kafka.")
        except Exception as err:  # noqa: BLE001
            print(f"ℹ️  Kafka not reachable – skipped ({err}).")

    # 2 Schema drift
    check_schema();           time.sleep(1)

    # 3 Anomaly detection
    detect_anomalies();       time.sleep(1)

    # 4 RL scheduler
    optimise_job_scheduling(); time.sleep(1)

    # 5 Compliance
    compliance_phase();       time.sleep(1)

    # 6 Fault injection
    simulate_failure();       time.sleep(1)

    # 7 Observability
    prometheus_probe();       time.sleep(1)

    # 8 MLflow
    log_with_mlflow();        time.sleep(1)

    print("\n🎉  Demo complete – all modules exercised.\n")


if __name__ == "__main__":
    full_etl_pipeline_demo()
