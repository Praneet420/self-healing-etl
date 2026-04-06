"""
notebook_exporter.py
Converts .ipynb notebooks into clean, annotated PDFs for submission or archival.

Depends on nbconvert + xelatex.

Author: Praneet Patnaik
"""

import os
import subprocess
import logging

logger = logging.getLogger("NotebookExporter")
logging.basicConfig(level=logging.INFO)

def export_to_pdf(notebook_path: str, output_path: str = None):
    """
    Converts a notebook to PDF using nbconvert and LaTeX.
    """
    if not notebook_path.endswith(".ipynb"):
        raise ValueError("Input must be a .ipynb file")

    output_path = output_path or notebook_path.replace(".ipynb", ".pdf")

    try:
        logger.info(f"📤 Exporting {notebook_path} to PDF...")
        cmd = f"jupyter nbconvert --to pdf \"{notebook_path}\" --output \"{output_path}\""
        subprocess.run(cmd, shell=True, check=True)
        logger.info(f"✅ Exported to {output_path}")
        return output_path
    except subprocess.CalledProcessError:
        logger.error("❌ Export failed — check LaTeX install or notebook syntax.")
        return None
