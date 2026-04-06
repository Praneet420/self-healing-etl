"""
glossary_builder.py
Automatically extracts key technical terms and builds a glossary.

Uses frequency + position heuristics. Optionally extend with LLMs later.

Author: Praneet Patnaik
"""

import re
from collections import Counter
import logging
import os

logger = logging.getLogger("GlossaryBuilder")
logging.basicConfig(level=logging.INFO)

GLOSSARY_PATH = "documents/ai_generated/thesis_glossary.txt"

def extract_terms(text: str, top_n: int = 20):
    """
    Extract candidate terms based on capitalization, frequency, and length.
    """
    words = re.findall(r'\b[A-Z][a-zA-Z]{2,}\b', text)
    counts = Counter(words)
    common = counts.most_common(top_n)
    return {word: f"Definition for '{word}' goes here." for word, _ in common}

def generate_glossary(text: str, label: str = "default"):
    logger.info("📖 Building glossary...")
    terms = extract_terms(text)

    glossary = [f"# Glossary: {label}\n"]
    for term, definition in terms.items():
        glossary.append(f"**{term}** – {definition}")

    os.makedirs(os.path.dirname(GLOSSARY_PATH), exist_ok=True)
    with open(GLOSSARY_PATH, "w") as f:
        f.write("\n\n".join(glossary))

    logger.info(f"✅ Glossary saved to: {GLOSSARY_PATH}")
    return GLOSSARY_PATH
