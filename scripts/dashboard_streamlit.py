"""
Streamlit Dashboard for Self-Healing ETL Pipeline
Alternative dashboard using Streamlit
"""

import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
import time

# Page config
st.set_page_config(
    page_title="Self-Healing ETL Dashboard",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title
st.title("🧠 Self-Healing ETL Dashboard")
st.markdown("---")

# Helper function to load JSON
def load_json(path):
    try:
        if os.path.exists(path):
            with open(path, "r") as f:
                return json.load(f)
        return []
    except:
        return []

# Auto-refresh
if st.button("🔄 Refresh Data"):
    st.rerun()

# Add auto-refresh checkbox
auto_refresh = st.sidebar.checkbox("Auto-refresh (10s)", value=False)
if auto_refresh:
    time.sleep(10)
    st.rerun()

# Load data
health_data = load_json("data/logs/dev/health_status.json")
trust_scores = load_json("data/logs/dev/trust_scores.json")
experiments = load_json("data/logs/audit/experiment_tags.json")
notifications = load_json("data/logs/dev/ui_notifications.json")

# Create columns for layout
col1, col2, col3 = st.columns(3)

# System Status
with col1:
    st.subheader("📊 System Status")
    if health_data:
        latest_health = health_data[-1]
        status = latest_health.get("status", "unknown")
        if status == "healthy":
            st.success(f"✅ {status.upper()}")
        else:
            st.error(f"⚠️ {status.upper()}")
        st.write(f"**Message:** {latest_health.get('message', 'N/A')}")
        st.write(f"**Time:** {latest_health.get('timestamp', 'N/A')}")
    else:
        st.info("No health data available")

# Trust Score
with col2:
    st.subheader("🎯 Current Trust Score")
    if trust_scores:
        latest_trust = trust_scores[-1]
        score = latest_trust.get("score", 0)
        
        # Create gauge chart
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = score,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Trust Score"},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkgreen" if score > 80 else "orange" if score > 50 else "red"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 80], 'color': "gray"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        fig.update_layout(height=250)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No trust score data")

# Latest Experiment
with col3:
    st.subheader("🔬 Latest Experiment")
    if experiments:
        latest_exp = experiments[-1]
        st.write(f"**ID:** `{latest_exp.get('experiment_id', 'N/A')}`")
        st.write(f"**Status:** {latest_exp.get('status', 'N/A')}")
        st.write(f"**Mode:** {latest_exp.get('mode', 'N/A')}")
        st.write(f"**Time:** {latest_exp.get('timestamp', 'N/A')[:19]}")
    else:
        st.info("No experiments recorded")

st.markdown("---")

# Trust Score History Chart
if trust_scores and len(trust_scores) > 1:
    st.subheader("📈 Trust Score History")
    
    # Prepare data
    df_trust = pd.DataFrame(trust_scores)
    
    # Create line chart
    fig = px.line(df_trust, x='timestamp', y='score', 
                  title='Trust Score Over Time',
                  labels={'score': 'Trust Score', 'timestamp': 'Time'})
    fig.update_yaxis(range=[0, 105])
    fig.add_hline(y=90, line_dash="dash", line_color="green", 
                  annotation_text="Target")
    fig.add_hline(y=50, line_dash="dash", line_color="red", 
                  annotation_text="Critical")
    
    st.plotly_chart(fig, use_container_width=True)

# Notifications Section
st.subheader("📢 Recent Notifications")
if notifications:
    # Show last 10 notifications
    for notif in notifications[-10:][::-1]:
        notif_type = notif.get("type", "info")
        notif_text = notif.get("text", "")
        notif_time = notif.get("time", "")
        
        if notif_type == "success":
            st.success(f"✅ {notif_time[:19]} - {notif_text}")
        elif notif_type == "error":
            st.error(f"❌ {notif_time[:19]} - {notif_text}")
        else:
            st.info(f"ℹ️ {notif_time[:19]} - {notif_text}")
else:
    st.info("No notifications yet")

# Sidebar - Configuration Info
st.sidebar.title("⚙️ Configuration")
st.sidebar.write("**Pipeline Status**")

# Check if pipeline is configured
config_path = "config/settings.yaml"
if os.path.exists(config_path):
    st.sidebar.success("✅ Configuration loaded")
else:
    st.sidebar.warning("⚠️ No configuration found")

# Show data sources
st.sidebar.write("**Data Sources**")
data_files = ["sample_data.csv", "sample_tabular.csv", "gdelt_events_sample.CSV"]
for file in data_files:
    path = f"data/raw/{file}"
    if os.path.exists(path):
        st.sidebar.write(f"✅ {file}")
    else:
        st.sidebar.write(f"❌ {file}")

# ML Models status
st.sidebar.write("**ML Models**")
models = ["schema_drift_detector.pkl", "tabular_isolation_forest.pkl", "lstm_autoencoder.h5"]
for model in models:
    path = f"ml/models/{model}"
    if os.path.exists(path):
        st.sidebar.write(f"✅ {model[:20]}...")
    else:
        st.sidebar.write(f"❌ {model[:20]}...")

# Footer
st.sidebar.markdown("---")
st.sidebar.write("**Quick Actions**")
if st.sidebar.button("🚀 Run Pipeline"):
    st.sidebar.info("Run: `python scripts/start_pipeline.py`")
if st.sidebar.button("📊 View Logs"):
    st.sidebar.info("Check: `data/logs/` directory")

# Instructions at bottom
st.markdown("---")
st.info("""
**Dashboard Instructions:**
- Click 'Refresh Data' to update manually
- Enable 'Auto-refresh' in sidebar for automatic updates
- Run pipeline: `python scripts/start_pipeline.py --mode pipeline`
- Dashboard updates from log files in `data/logs/` directory
""")

# Show timestamp
st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")