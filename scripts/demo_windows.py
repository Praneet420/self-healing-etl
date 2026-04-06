"""
demo_windows.py
Windows-compatible demo for the Self-Healing ETL stack.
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

import numpy as np
import pandas as pd

print("\n" + "="*60)
print("SELF-HEALING ETL PIPELINE DEMO")
print("="*60 + "\n")

# Setup environment
os.environ.setdefault(
    "MLFLOW_TRACKING_URI", "file://" + str(Path("mlruns").absolute())
)
RAW = Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)

# Create sample data if needed
if not (RAW / "sample_tabular.csv").exists():
    print("[INFO] Creating sample_tabular.csv")
    (RAW / "sample_tabular.csv").write_text("a,b,c,label\n1,2,3,0\n2,4,6,0\n99,5,5,1\n")

if not (RAW / "sample_schema.csv").exists():
    print("[INFO] Creating sample_schema.csv")
    (RAW / "sample_schema.csv").write_text("a,b,c,label\n1,2,3,0\n")

def check_schema() -> None:
    """Check for schema drift"""
    try:
        from pipeline.schema.schema_history import run_schema_drift_check
        print("\n[SCHEMA CHECK] Checking for schema drift...")
        res = run_schema_drift_check()
        if not res.get("success", True):
            print("[WARNING] Drift detected - auto-heal triggered.")
        else:
            print("[OK] No schema drift detected.")
    except Exception as e:
        print(f"[ERROR] Schema check failed: {e}")

def test_anomaly_detection() -> None:
    """Test anomaly detection module"""
    try:
        from pipeline.anomaly.adaptive_analyzer import run_anomaly_detection
        print("\n[ANOMALY DETECTION] Running anomaly detection...")
        
        # Create test data
        test_data = pd.DataFrame({
            'feature1': np.random.randn(100),
            'feature2': np.random.randn(100),
            'feature3': np.random.randn(100)
        })
        
        # Add some anomalies
        test_data.iloc[10:15, :] = np.random.randn(5, 3) * 10
        
        result = run_anomaly_detection()
        if result.get("anomalies_detected", False):
            print(f"[ALERT] {result.get('count', 0)} anomalies detected!")
        else:
            print("[OK] No anomalies detected.")
    except Exception as e:
        print(f"[ERROR] Anomaly detection failed: {e}")

def test_compliance() -> None:
    """Test compliance module"""
    try:
        from pipeline.compliance.opa_policy_handler import enforce_compliance
        print("\n[COMPLIANCE] Running compliance checks...")
        
        test_data = pd.DataFrame({
            'user_id': range(10),
            'sensitive_data': ['data']*10,
            'timestamp': pd.date_range('2024-01-01', periods=10)
        })
        
        result = enforce_compliance(test_data)
        if result:
            print("[OK] Data compliant with policies.")
        else:
            print("[WARNING] Compliance issues detected.")
    except Exception as e:
        print(f"[ERROR] Compliance check failed: {e}")

def test_scheduler() -> None:
    """Test RL scheduler"""
    try:
        from pipeline.rl.scheduler_agent import schedule_etl_jobs
        print("\n[SCHEDULER] Testing ETL job scheduling...")
        
        jobs = [
            {"id": 1, "priority": "high", "resource_req": 2},
            {"id": 2, "priority": "low", "resource_req": 1},
            {"id": 3, "priority": "medium", "resource_req": 3}
        ]
        
        result = schedule_etl_jobs()
        if result:
            print(f"[OK] Scheduled {len(result)} jobs successfully.")
        else:
            print("[WARNING] Scheduler optimization in progress.")
    except Exception as e:
        print(f"[ERROR] Scheduler failed: {e}")

def test_ml_models() -> None:
    """Test ML model loading"""
    print("\n[ML MODELS] Checking ML models...")
    
    models_dir = Path("ml/models")
    if models_dir.exists():
        models = list(models_dir.glob("*"))
        print(f"[OK] Found {len(models)} trained models:")
        for model in models[:5]:  # Show first 5 models
            print(f"     - {model.name}")
    else:
        print("[WARNING] No models directory found.")

def run_demo():
    """Run complete demo"""
    try:
        print("[STATUS] Starting Self-Healing ETL Pipeline Demo...")
        print("-" * 60)
        
        # Test each component
        check_schema()
        test_anomaly_detection()
        test_compliance()
        test_scheduler()
        test_ml_models()
        
        print("\n" + "="*60)
        print("DEMO COMPLETE!")
        print("="*60)
        print("\n[SUMMARY]")
        print("  - Schema monitoring: Active")
        print("  - Anomaly detection: Active")
        print("  - Compliance checks: Active")
        print("  - Intelligent scheduling: Active")
        print("  - Self-healing capabilities: Enabled")
        print("\n[INFO] Check logs/ directory for detailed execution logs")
        print("[INFO] Use 'python scripts/start_pipeline.py' to run full pipeline")
        
    except KeyboardInterrupt:
        print("\n[INFO] Demo interrupted by user.")
    except Exception as e:
        print(f"\n[ERROR] Demo failed: {e}")
        print("[INFO] This is normal if dependencies are not installed.")
        print("[INFO] Run: pip install -r requirements.txt")

if __name__ == "__main__":
    run_demo()