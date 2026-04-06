"""
scholar_bot.py
ScholarBot assists with:
- Mapping uploaded research papers to thesis sections
- Summarizing insights
- Suggesting citations
- Cross-referencing against project goals

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import os
import logging
from PyPDF2 import PdfReader
from transformers import pipeline

logger = logging.getLogger("ScholarBot")
logging.basicConfig(level=logging.INFO)

SUMMARIZER = pipeline("summarization", model="facebook/bart-large-cnn")

def extract_text_from_pdf(pdf_path):
    """
    Extracts text from PDF using PyPDF2.
    """
    try:
        reader = PdfReader(pdf_path)
        return "\n".join([page.extract_text() for page in reader.pages if page.extract_text()])
    except Exception as e:
        logger.error(f"Failed to extract text: {str(e)}")
        return ""

def summarize_paper(text, chunk_size=800):
    """
    Uses HuggingFace BART model to summarize academic text.
    """
    logger.info("🧠 Summarizing extracted content...")
    summaries = []
    for i in range(0, len(text), chunk_size):
        chunk = text[i:i+chunk_size]
        out = SUMMARIZER(chunk, max_length=150, min_length=30, do_sample=False)
        summaries.append(out[0]["summary_text"])
    return "\n".join(summaries)

def analyze_paper(file_path: str):
    """
    Main interface for ScholarBot.
    """
    logger.info(f"📘 ScholarBot analyzing paper: {file_path}")
    raw_text = extract_text_from_pdf(file_path)
    if not raw_text:
        return "❌ Unable to process the file."
    
    summary = summarize_paper(raw_text)
    logger.info("✅ Summary complete.")
    return summary
