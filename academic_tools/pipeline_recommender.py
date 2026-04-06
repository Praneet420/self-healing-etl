"""
pipeline_recommender.py
Analyzes pipeline configuration, recent logs, and schema/anomaly patterns
to recommend new or enhanced modules.

Helps:
- Detect what's missing (e.g. no XAI, no compliance layer)
- Suggest improvements (e.g. SHAP + PPO, or fallback manager)

Author: Praneet Patnaik
"""

import logging
import json
import os

logger = logging.getLogger("PipelineRecommender")
logging.basicConfig(level=logging.INFO)

MODULE_CONFIG = "config/modules.yaml"
LOGS_PATH = "data/logs/dev/health_status.json"
SCHEMA_PATH = "data/logs/dev/schema_drift.json"
ANOMALY_PATH = "data/logs/dev/anomaly_summary.json"

def load(path):
    if not os.path.exists(path): return {}
    with open(path, "r") as f:
        if path.endswith(".json"): return json.load(f)
        import yaml; return yaml.safe_load(f)

def recommend_pipeline_changes():
    logger.info("🔧 Analyzing pipeline and generating recommendations...")
    mods = load(MODULE_CONFIG)
    health = load(LOGS_PATH)
    schema = load(SCHEMA_PATH)
    anomaly = load(ANOMALY_PATH)

    recs = []

    # Health pattern: too many recent failures
    if health and len(health) >= 3 and all(h['status'] == "unhealthy" for h in health[-3:]):
        recs.append("🔥 Frequent pipeline crashes — consider enhancing fallback_manager.py or RL scheduler tuning.")

    # Missing modules
    if not mods.get("compliance", {}).get("enabled", False):
        recs.append("🛡️ Enable compliance layer (OPA + Vault) for GDPR or SOC2 alignment.")

    if not mods.get("xai", {}).get("enabled", False):
        recs.append("🧠 Add explainability (SHAP Explorer, explainer_bot.py) for model transparency.")

    if not mods.get("rl_scheduler", {}).get("enabled", False):
        recs.append("⚙️ RL Scheduler not enabled — enable PPO for smart retry/reorder logic.")

    if schema and "changes" in schema and len(schema["changes"]) > 3:
        recs.append("🧬 Frequent schema drift — consider more aggressive drift pattern validation or fallback rules.")

    if anomaly and anomaly.get("summary", {}).get("anomaly_rate", 0) > 0.3:
        recs.append("📉 High anomaly rate — review detection thresholds or use ensemble models.")

    return recs if recs else ["✅ No critical gaps found. Pipeline configuration appears optimal."]

