"""
sample_plugin_model.py
Demonstrates a pluggable ML model for ETL layers.

Use Case:
- Drop in custom model for anomaly detection, trust scoring, or schema analysis.
- Interface compatible with the ETL orchestrator.

Author: Praneet Patnaik
"""

import numpy as np
import logging

logger = logging.getLogger("PluginModel")

class SamplePluginModel:
    """
    A dummy model to illustrate the interface expected by the pipeline.
    Replace with real model logic (e.g., AutoML, third-party models).
    """

    def __init__(self, config=None):
        self.config = config or {}
        logger.info("🔌 Sample Plugin Model initialized.")

    def load(self, path=None):
        logger.info("📦 (Mock) model loaded.")
        # In real case: load weights from path

    def predict(self, input_data):
        """
        Simulated prediction method.
        Args:
            input_data (np.ndarray or pd.DataFrame): Input features
        Returns:
            dict: {"prediction": int, "confidence": float}
        """
        score = np.random.rand()
        label = int(score > 0.6)
        return {
            "prediction": label,
            "confidence": round(score, 3)
        }

    def explain(self, input_data):
        """
        Simulated XAI placeholder.
        """
        return {
            "top_feature": "column_A",
            "importance": 0.72,
            "message": "column_A is driving the drift score."
        }
