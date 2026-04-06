"""
report_builder.py
Auto-generates academic-style reports for pipeline performance, drift summaries,
anomalies, trust score analytics, and compliance.

Outputs Markdown or LaTeX-ready reports.

Author: Praneet Patnaik
"""

import os
import json
from datetime import datetime
import logging

logger = logging.getLogger("ReportBuilder")
logging.basicConfig(level=logging.INFO)

TRUST_LOG = "data/logs/dev/trust_scores.json"
ANOMALY_LOG = "data/logs/dev/anomaly_summary.json"
SCHEMA_LOG = "data/logs/dev/schema_drift.json"

REPORT_PATH = "documents/ai_generated/etl_summary_report.md"

def load_json(path):
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return {}

def generate_report():
    logger.info("📄 Generating auto-report...")
    trust_data = load_json(TRUST_LOG)
    anomaly_data = load_json(ANOMALY_LOG)
    schema_data = load_json(SCHEMA_LOG)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report = [f"# 📊 Self-Healing ETL Summary Report\n\n*Generated on {now}*\n"]

    # Trust Summary
    if trust_data:
        last = trust_data[-1]
        report.append("## 🔐 Trust Score Summary")
        report.append(f"- Last Score: {last['score']} / 100")
        report.append(f"- Quality: {last.get('quality')}, Anomaly: {last.get('anomaly')}, Schema: {last.get('schema')}, Compliance: {last.get('compliance')}")

    # Anomalies
    if anomaly_data:
        report.append("\n## ❗ Anomaly Summary")
        for k, v in anomaly_data.get("details", {}).items():
            report.append(f"- {k.capitalize()}: {v.get('count', 0)} instances")

    # Schema Drift
    if schema_data:
        report.append("\n## 🧬 Schema Drift Highlights")
        changes = schema_data.get("changes", [])
        for change in changes[:5]:
            report.append(f"- Column `{change['column']}` changed from `{change['old']}` to `{change['new']}`")

    # Final Score
    report.append("\n---\n_Report auto-generated using AI-enhanced pipeline monitor._")

    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(report))

    logger.info(f"✅ Report saved: {REPORT_PATH}")
    return REPORT_PATH
