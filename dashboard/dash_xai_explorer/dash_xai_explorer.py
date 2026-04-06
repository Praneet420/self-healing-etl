"""
dash_xai_explorer.py
Visual interactive dashboard using Dash + SHAP to explain predictions made by ML models.

Renders:
- Force plots for individual predictions
- Global feature importance
- SHAP summary plot

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import shap
import pandas as pd
import numpy as np
import pickle
import os
import logging
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

from sklearn.ensemble import RandomForestClassifier

logger = logging.getLogger("XAIExplorer")
logging.basicConfig(level=logging.INFO)

# Load data and model
DATA_PATH = "data/raw/sample_tabular.csv"
MODEL_PATH = "ml/plugins/sample_plugin_model.pkl"

df = pd.read_csv(DATA_PATH)
X = df.select_dtypes(include=np.number).fillna(0)

# Load model or fallback to train quick one
if os.path.exists(MODEL_PATH):
    model = pickle.load(open(MODEL_PATH, "rb"))
else:
    y = np.random.randint(0, 2, size=X.shape[0])
    model = RandomForestClassifier().fit(X, y)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X)

# Init Dash app
app = dash.Dash(__name__)
app.title = "XAI SHAP Explorer"

app.layout = html.Div([
    html.H1("🔬 SHAP Explainability Explorer", style={"textAlign": "center"}),

    html.Label("Select a Sample (Row ID):"),
    dcc.Slider(id="row-slider", min=0, max=min(100, len(X)-1), step=1, value=0),

    dcc.Graph(id="force-plot"),
    dcc.Graph(id="summary-plot"),
    dcc.Graph(id="global-feature-importance")
])

@app.callback(
    [Output("force-plot", "figure"),
     Output("summary-plot", "figure"),
     Output("global-feature-importance", "figure")],
    [Input("row-slider", "value")]
)
def update_shap_viz(row_id):
    """
    Updates all visualizations based on selected row/sample.
    """
    logger.info(f"Generating SHAP visualizations for row {row_id}...")
    try:
        sample_values = shap_values[1][row_id]
        base_value = explainer.expected_value[1]
        feature_names = X.columns.tolist()

        # Force plot → Waterfall style
        force_fig = px.bar(
            x=feature_names,
            y=sample_values,
            title=f"SHAP Contribution for Row #{row_id}",
            labels={"x": "Feature", "y": "SHAP Value"},
            color=sample_values,
            color_continuous_scale="RdBu"
        )

        # SHAP summary
        summary_data = pd.DataFrame(shap_values[1], columns=feature_names)
        summary_fig = px.box(summary_data, points="all", title="SHAP Summary Plot")

        # Global Feature Importance
        global_importance = np.abs(shap_values[1]).mean(axis=0)
        global_fig = px.bar(
            x=feature_names,
            y=global_importance,
            title="Global Feature Importance",
            labels={"x": "Feature", "y": "Mean |SHAP Value|"}
        )

        return force_fig, summary_fig, global_fig
    except Exception as e:
        logger.error(f"Failed to render SHAP visuals: {str(e)}")
        return {}, {}, {}

if __name__ == "__main__":
    app.run_server(debug=True, port=8052)
