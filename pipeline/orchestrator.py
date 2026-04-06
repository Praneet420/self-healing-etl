"""
orchestrator.py
Main orchestration logic for the self-healing ETL pipeline.

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import time
import logging
from pipeline.utils.feature_flags import is_enabled
from pipeline.utils.fallback_manager import trigger_fallback
from pipeline.utils.health_notifier import notify_health_status
from pipeline.schema.schema_history import run_schema_drift_check
from pipeline.anomaly.adaptive_analyzer import run_anomaly_detection
from pipeline.rl.scheduler_agent import schedule_etl_jobs
from pipeline.trust.trust_score_calculator import calculate_trust_score
from pipeline.autotagging.experiment_tagger import tag_experiment
from pipeline.compliance.opa_policy_handler import enforce_compliance

# Configure logging
logger = logging.getLogger("Orchestrator")
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def orchestrate_pipeline():
    """
    The main function responsible for coordinating all pipeline modules in a sequential or conditional flow.
    """
    logger.info("🚀 Starting the Self-Healing ETL Orchestration Process...")

    try:
        # Step 1: Schema Drift Detection
        if is_enabled("schema_drift_detection"):
            logger.info("🔍 Checking for schema drift...")
            schema_status = run_schema_drift_check()
            if not schema_status["success"]:
                logger.warning("⚠️ Schema drift detected!")
                trigger_fallback(reason="schema_drift", details=schema_status)
            else:
                logger.info("✅ Schema is consistent.")

        # Step 2: Anomaly Detection
        if is_enabled("anomaly_detection"):
            logger.info("📈 Running anomaly detection...")
            anomalies = run_anomaly_detection()
            if anomalies and anomalies["detected"]:
                logger.warning("⚠️ Anomalies detected in input data.")
                trigger_fallback(reason="data_anomaly", details=anomalies)
            else:
                logger.info("✅ No anomalies found.")

        # Step 3: Trust Score
        logger.info("🧠 Calculating trust score...")
        trust_score = calculate_trust_score()
        logger.info(f"🔐 Data Trust Score: {trust_score}/100")

        # Step 4: Compliance Enforcement
        if is_enabled("compliance"):
            logger.info("🛡️ Running compliance enforcement...")
            enforce_compliance()

        # Step 5: RL-based Job Scheduling
        if is_enabled("rl_scheduler"):
            logger.info("🤖 Optimizing ETL job scheduling using RL agent...")
            schedule_etl_jobs()

        # Step 6: Tag experiment
        tag_experiment(status="complete")

        logger.info("🎯 ETL pipeline execution complete. Monitoring health status...")
        notify_health_status(success=True)

    except Exception as e:
        logger.error(f"❌ Pipeline orchestration failed: {str(e)}")
        notify_health_status(success=False, message=str(e))
        trigger_fallback(reason="orchestrator_exception", details={"error": str(e)})


if __name__ == "__main__":
    orchestrate_pipeline()
