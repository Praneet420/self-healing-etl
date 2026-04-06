"""
user_style_rl_agent.py
Reinforcement learning agent that fine-tunes AI writing suggestions
based on user feedback over time.

Tracks:
- User approval
- Rewrites
- Length preference
- Formality preference

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import logging
import json
import os
from datetime import datetime

logger = logging.getLogger("StyleAgent")
logging.basicConfig(level=logging.INFO)

STYLE_MEMORY_PATH = "thesis_writer_ai/learning_logs/style_feedback.json"

def load_memory():
    if os.path.exists(STYLE_MEMORY_PATH):
        with open(STYLE_MEMORY_PATH, "r") as f:
            return json.load(f)
    return {
        "formal_count": 0,
        "informal_count": 0,
        "preferred_length": "medium",
        "last_10_scores": []
    }

def save_memory(memory):
    os.makedirs(os.path.dirname(STYLE_MEMORY_PATH), exist_ok=True)
    with open(STYLE_MEMORY_PATH, "w") as f:
        json.dump(memory, f, indent=2)

def update_feedback(formality: str, score: int):
    """
    Updates memory based on user's approval score and tone.

    Args:
        formality (str): 'formal' or 'informal'
        score (int): rating from 0–10
    """
    logger.info(f"🧠 Updating style memory... tone={formality}, score={score}")
    memory = load_memory()

    if formality == "formal":
        memory["formal_count"] += 1
    else:
        memory["informal_count"] += 1

    memory["last_10_scores"].append(score)
    memory["last_10_scores"] = memory["last_10_scores"][-10:]

    # Adapt length preference if many scores are low for long output
    if sum(memory["last_10_scores"][-3:]) / 3 < 5:
        memory["preferred_length"] = "short"
    elif sum(memory["last_10_scores"][-3:]) / 3 > 8:
        memory["preferred_length"] = "long"
    else:
        memory["preferred_length"] = "medium"

    save_memory(memory)

def get_current_style():
    """
    Returns current user-adapted style configuration.
    """
    memory = load_memory()
    dominant_tone = "formal" if memory["formal_count"] >= memory["informal_count"] else "informal"
    return {
        "tone": dominant_tone,
        "length": memory["preferred_length"]
    }
