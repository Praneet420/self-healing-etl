"""
grammar_beautifier.py
Corrects grammar and improves structure while preserving original meaning.

Author: Praneet Patnaik
"""

import logging
from functools import lru_cache
from transformers import pipeline

logger = logging.getLogger("Beautifier")
logging.basicConfig(level=logging.INFO)


@lru_cache(maxsize=1)
def _get_grammar():
    return pipeline("text2text-generation", model="pszemraj/flan-t5-large-grammar-synthesis")


def beautify(paragraph: str) -> str:
    logger.info("Beautifying paragraph...")
    output = _get_grammar()(paragraph, max_length=300)[0]
    return output["generated_text"]
