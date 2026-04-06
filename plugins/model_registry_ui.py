"""
model_registry_ui.py
Displays registered ML models with metadata.

Can be integrated with CLI or exposed in Streamlit/Dash.

Author: Praneet Patnaik
"""

import os
import json

REGISTRY_PATH = "ml/models/registry.json"

def list_models():
    if not os.path.exists(REGISTRY_PATH):
        return []

    with open(REGISTRY_PATH, "r") as f:
        return json.load(f)

def add_model_entry(name, path, tags=None):
    entry = {
        "name": name,
        "path": path,
        "tags": tags or {}
    }

    models = list_models()
    models.append(entry)

    with open(REGISTRY_PATH, "w") as f:
        json.dump(models, f, indent=2)

    return entry
