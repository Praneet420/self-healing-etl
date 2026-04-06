"""
visualization_engine.py
Generates publish-ready figures for academic use from ETL logs, concepts, trust metrics.

Use Cases:
- Thesis report illustrations
- Presentations or posters
- Integration with LaTeX (via PNG, PDF)

Visual Types:
- Trust Score Trends
- Schema Drift Graphs
- Conceptual Diagrams (auto-labeled)

Author: Praneet Patnaik
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import logging
import json

logger = logging.getLogger("VizEngine")
logging.basicConfig(level=logging.INFO)

TRUST_LOG = "data/logs/dev/trust_scores.json"
OUTPUT_DIR = "documents/ai_generated/figures/"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def plot_trust_score_trend():
    """
    Plots trust score trend over time from logs.
    """
    logger.info("📈 Generating trust score plot...")
    if not os.path.exists(TRUST_LOG):
        logger.warning("No trust log found.")
        return None

    with open(TRUST_LOG, "r") as f:
        data = json.load(f)

    df = pd.DataFrame(data)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    plt.figure(figsize=(10, 5))
    sns.lineplot(data=df, x="timestamp", y="score", marker="o")
    plt.title("📊 Trust Score Over Time")
    plt.ylabel("Trust Score")
    plt.xlabel("Timestamp")
    plt.xticks(rotation=30)
    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "trust_score_trend.png")
    plt.savefig(out_path)
    logger.info(f"✅ Saved trust score plot → {out_path}")
    return out_path

def plot_concept_diagram(title: str = "Self-Healing ETL Components"):
    """
    Creates a labeled concept diagram (basic block diagram).
    """
    import graphviz

    dot = graphviz.Digraph(comment="ETL Concept Diagram")
    dot.attr(rankdir='LR')

    dot.node("A", "Data Ingestion\n(Kafka/NiFi)")
    dot.node("B", "Schema Drift Detection\n(LLM)")
    dot.node("C", "Anomaly Detection\n(Autoencoders)")
    dot.node("D", "RL Scheduler\n(PPO)")
    dot.node("E", "Compliance Layer\n(OPA + Vault)")
    dot.node("F", "Trust Scoring\n& Recovery")

    dot.edges(["AB", "BC", "CD", "DE", "EF"])

    out_path = os.path.join(OUTPUT_DIR, "etl_concept_diagram")
    dot.render(out_path, format="png", cleanup=True)
    logger.info(f"📌 Concept diagram generated → {out_path}.png")
    return out_path + ".png"
