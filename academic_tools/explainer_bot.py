"""
explainer_bot.py
Explains AI/ML components (models, algorithms, modules) in human-readable, thesis-friendly language.

Examples:
- PPO → reinforcement learning policy agent logic
- SHAP → explainable feature attribution
- Autoencoders → anomaly detection use cases

Use this to:
- Write thesis sections
- Prepare viva explanations
- Translate technical parts into academic prose

Author: Praneet Patnaik
"""

import logging
from transformers import pipeline

logger = logging.getLogger("ExplainerBot")
logging.basicConfig(level=logging.INFO)

EXPLAINER = pipeline("text2text-generation", model="pszemraj/flan-t5-large-grammar-synthesis")

def explain_concept(concept: str, context: str = "AI/ML") -> str:
    """
    Explains an AI/ML topic in clear academic prose.

    Args:
        concept (str): e.g., "SHAP", "PPO", "Autoencoder"
        context (str): optional — "data pipelines", "RL", "explainability"

    Returns:
        str: natural-language explanation
    """
    logger.info(f"📘 Explaining concept: {concept}")
    prompt = f"Explain the concept of {concept} in the context of {context} in an academic, thesis-style tone."
    result = EXPLAINER(prompt, max_length=300, do_sample=False)[0]
    return result["generated_text"]
