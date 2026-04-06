"""
auto_drafter.py
Generates academic paragraphs from structured prompts using T5/LLM pipelines.

Features:
- Topic-based academic drafting
- Structured output (intro → body → conclusion)
- Integration-ready with reinforcement learning agents

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import logging
from functools import lru_cache
from transformers import pipeline

logger = logging.getLogger("AutoDrafter")
logging.basicConfig(level=logging.INFO)


@lru_cache(maxsize=1)
def _get_generator():
    """Lazy-load so importing `ai.writer_core` does not download weights at import time."""
    return pipeline("text2text-generation", model="google/flan-t5-large")


def draft_paragraph(topic: str, tone: str = "academic", length: str = "medium") -> str:
    """
    Generates a paragraph given a research topic.

    Args:
        topic (str): Thesis topic or prompt.
        tone (str): Writing tone (academic, explanatory).
        length (str): Desired length (short, medium, long).

    Returns:
        str: Drafted paragraph.
    """
    logger.info("Drafting paragraph on: %s", topic)
    prompt = f"Write a {length} {tone} paragraph about: {topic}"
    result = _get_generator()(prompt, max_length=300)[0]["generated_text"]
    return result
