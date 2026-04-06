"""
feature_flags.py
Module for dynamically enabling/disabling pipeline modules via configuration.

Reads: config/modules.yaml

Enables:
- Conditional execution in orchestrator
- Fast prototyping or experimentation
- Toggle modules without code changes

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import yaml
import logging

logger = logging.getLogger("FeatureFlags")
logging.basicConfig(level=logging.INFO)

CONFIG_PATH = "config/modules.yaml"

def load_feature_flags() -> dict:
    """
    Loads feature flags from the YAML config file.
    """
    try:
        with open(CONFIG_PATH, "r") as f:
            flags = yaml.safe_load(f)
        return flags.get("modules", {})
    except Exception as e:
        logger.error(f"Failed to load feature flags: {str(e)}")
        return {}

FEATURES = load_feature_flags()

def is_enabled(feature_key: str) -> bool:
    """
    Checks if a specific feature or nested module is enabled.

    Usage:
        is_enabled("anomaly_detection") → True
        is_enabled("multi_agent.memory_passing") → True
    """
    try:
        keys = feature_key.split(".")
        val = FEATURES
        for k in keys:
            val = val[k]
        return val is True
    except KeyError:
        logger.warning(f"[⚠️ Feature Missing] '{feature_key}' not found. Defaulting to False.")
        return False
    except Exception as e:
        logger.error(f"Error checking feature '{feature_key}': {str(e)}")
        return False
