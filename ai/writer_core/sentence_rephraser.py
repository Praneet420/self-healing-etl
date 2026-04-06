"""
sentence_rephraser.py
Paraphrases user sentences to improve fluency, grammar, and structure.

Uses:
- T5-based paraphrasing
- Configurable style enforcement

Author: Praneet Patnaik
"""

import logging
from functools import lru_cache
from transformers import pipeline

logger = logging.getLogger("Rephraser")
logging.basicConfig(level=logging.INFO)


@lru_cache(maxsize=1)
def _get_paraphrase():
    return pipeline("text2text-generation", model="Vamsi/T5_Paraphrase_Paws")


def rephrase(sentence: str) -> str:
    logger.info("Rephrasing sentence...")
    output = _get_paraphrase()(f"paraphrase: {sentence}", max_length=256)[0]
    return output["generated_text"]
