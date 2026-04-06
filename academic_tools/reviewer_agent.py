"""
reviewer_agent.py
Simulates an academic reviewer.

Provides:
- Feedback on thesis coherence and academic tone
- Suggestions for clarity, structure, and flow
- Flagged weaknesses in argumentation

This agent is DISABLED by default (enable in mode_controller or CLI).

Author: Praneet Patnaik
"""

import logging
from transformers import pipeline
from academic_tools.mode_controller import is_reviewer_enabled

logger = logging.getLogger("ReviewerAgent")
logging.basicConfig(level=logging.INFO)

REVIEWER = pipeline("text2text-generation", model="pszemraj/led-large-book-summary")

REVIEWER_ENABLED = False  # Toggle manually or via mode_controller


def review_paragraph(text: str) -> str:
    if not is_reviewer_enabled():
        logger.warning("ReviewerAgent is disabled.")
        return "⚠️ ReviewerAgent is currently disabled. Enable in `mode_controller.py` or from UI."

    logger.info("📋 Reviewing academic content...")
    result = REVIEWER(f"Review this academic text: {text}", max_length=256)[0]
    return result["generated_text"]
