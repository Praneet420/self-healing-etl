#!/usr/bin/env python
"""Quick start script for Self-Healing ETL Pipeline"""

import sys
import argparse
from pathlib import Path

# Add project root to path (this file lives in scripts/)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline.orchestrator import orchestrate_pipeline
import logging

def launch_dashboard():
    """Launch the dashboard UI"""
    try:
        from dashboard.app import launch_dashboard as _launch_dashboard
        _launch_dashboard()
    except ImportError:
        print("[WARNING] Dashboard module not fully configured.")
        print("[INFO] Trying Streamlit dashboard...")
        import subprocess
        subprocess.run([sys.executable, "-m", "streamlit", "run", "dashboard/app.py"])

def main():
    parser = argparse.ArgumentParser(description="Self-Healing ETL Pipeline")
    parser.add_argument("--mode", choices=["pipeline", "dashboard", "both"], 
                       default="pipeline", help="Run mode")
    parser.add_argument("--config", type=str, 
                       default="config/settings.yaml", help="Config file path")
    parser.add_argument("--continuous", action="store_true",
                       help="Run pipeline continuously")
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    if args.mode in ["pipeline", "both"]:
        print("\n" + "="*60)
        print("    STARTING SELF-HEALING ETL PIPELINE")
        print("="*60 + "\n")
        
        if args.continuous:
            print("[INFO] Running in continuous mode. Press Ctrl+C to stop.")
            import time
            while True:
                try:
                    orchestrate_pipeline()
                    print("\n[INFO] Pipeline cycle complete. Waiting 60 seconds...")
                    time.sleep(60)
                except KeyboardInterrupt:
                    print("\n[INFO] Pipeline stopped by user.")
                    break
                except Exception as e:
                    print(f"\n[ERROR] Pipeline error: {e}")
                    print("[INFO] Retrying in 30 seconds...")
                    time.sleep(30)
        else:
            orchestrate_pipeline()
            print("\n[INFO] Pipeline execution complete.")
        
    if args.mode in ["dashboard", "both"]:
        print("\n[INFO] Launching Dashboard...")
        launch_dashboard()

if __name__ == "__main__":
    main()
