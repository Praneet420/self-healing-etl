"""
formatting_engine.py
Adds structure to thesis paragraphs: indentation, references, emphasis formatting.

Used as the final step before LaTeX integration or markdown export.

Author: Praneet Patnaik
"""

import logging

logger = logging.getLogger("Formatter")
logging.basicConfig(level=logging.INFO)

def format_paragraph(text: str, as_latex: bool = True) -> str:
    """
    Returns paragraph in publication-ready format.

    Args:
        text (str): Raw paragraph.
        as_latex (bool): Whether to wrap for LaTeX.

    Returns:
        str: Formatted output.
    """
    if as_latex:
        return f"\\paragraph{{}} {text.strip()}\n"
    return f"\n{text.strip()}\n\n"
