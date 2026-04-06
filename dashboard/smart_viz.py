"""
smart_viz.py
Modular visualization engine for Smart ETL Insight Panels.

Renders:
- Schema drift heatmaps
- Anomaly detection overview
- Trust score radar
- Optional correlation plots

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import logging
import os
import json

logger = logging.getLogger("SmartViz")
logging.basicConfig(level=logging.INFO)

def plot_schema_drift_diff(old_schema: dict, new_schema: dict):
    """
    Visualizes schema drift between two versions of schema using diff heatmap.
    """
    logger.info("🔍 Visualizing schema drift...")

    old_keys = set(old_schema.keys())
    new_keys = set(new_schema.keys())
    all_keys = sorted(list(old_keys.union(new_keys)))

    data = []
    for k in all_keys:
        old = old_schema.get(k, "—")
        new = new_schema.get(k, "—")
        status = "Modified" if old != new else "Same"
        if old == "—":
            status = "Added"
        elif new == "—":
            status = "Removed"
        data.append((k, old, new, status))

    df = pd.DataFrame(data, columns=["Column", "Old Type", "New Type", "Status"])
    fig = px.imshow([[1 if row["Status"] != "Same" else 0 for _, row in df.iterrows()]],
                    labels=dict(x="Column", y="Drift"),
                    x=df["Column"].tolist(),
                    y=["Drift"],
                    color_continuous_scale="Reds")
    fig.update_layout(title="Schema Drift Heatmap")
    return fig


def plot_anomaly_summary(anomaly_results: dict):
    """
    Plots bar chart of anomalies by type.
    """
    logger.info("📈 Plotting anomaly detection summary...")
    if not anomaly_results or "details" not in anomaly_results:
        return go.Figure()

    details = anomaly_results["details"]
    fig = go.Figure(data=[
        go.Bar(name=key, x=[key], y=[res["count"] if "count" in res else 0])
        for key, res in details.items()
    ])
    fig.update_layout(title="🔍 Anomalies by Category", yaxis_title="Count")
    return fig


def plot_trust_radar(scores: dict):
    """
    Renders a radar chart of individual trust metrics.
    """
    logger.info("📊 Rendering trust score radar...")

    categories = ["Data Quality", "Anomaly", "Schema", "Compliance"]
    values = [
        scores.get("quality", 90),
        scores.get("anomaly", 85),
        scores.get("schema", 95),
        scores.get("compliance", 100)
    ]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='Trust Radar'
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        title="📡 Trust Score Breakdown"
    )
    return fig
