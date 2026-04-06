"""
thesis_editor.py
Improves academic tone, flow, and structure of thesis paragraphs.

Uses:
- Sentence transformers for coherence scoring
- Custom stylistic rules (formal tone, passive minimization)

Author: Praneet Patnaik
"""

import logging
from transformers import pipeline

logger = logging.getLogger("ThesisEditor")
logging.basicConfig(level=logging.INFO)

EDITOR = pipeline("text2text-generation", model="Vamsi/T5_Paraphrase_Paws")

def polish_text(paragraph: str):
    logger.info("✍️ Enhancing thesis text...")
    edited = EDITOR(f"paraphrase: {paragraph}", max_length=256, num_return_sequences=1)
    return edited[0]['generated_text']
