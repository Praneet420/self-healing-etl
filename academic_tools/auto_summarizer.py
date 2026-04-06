"""
auto_summarizer.py
Generates executive summaries from:
- Research papers (text, PDF, docx)
- ETL pipeline logs (JSON)
- Any long technical input

Uses BART or T5 transformers to generate high-quality summaries.

Author: Praneet Patnaik
"""

import logging
from transformers import pipeline
import os
from PyPDF2 import PdfReader
from docx import Document

logger = logging.getLogger("AutoSummarizer")
logging.basicConfig(level=logging.INFO)

SUMMARIZER = pipeline("summarization", model="facebook/bart-large-cnn")

def extract_text_from_file(path: str) -> str:
    ext = path.lower().split(".")[-1]
    if ext == "pdf":
        reader = PdfReader(path)
        return "\n".join([page.extract_text() for page in reader.pages if page.extract_text()])
    elif ext == "docx":
        doc = Document(path)
        return "\n".join([para.text for para in doc.paragraphs])
    else:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

def summarize_text(text: str, chunk_size: int = 900) -> str:
    """
    Chunks text and applies summarization model
    """
    if len(text) < chunk_size:
        return SUMMARIZER(text, max_length=200, min_length=50, do_sample=False)[0]["summary_text"]

    chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
    summaries = []
    for chunk in chunks:
        summary = SUMMARIZER(chunk, max_length=200, min_length=50, do_sample=False)[0]["summary_text"]
        summaries.append(summary)
    return "\n".join(summaries)

def summarize_file(file_path: str, save_path="documents/ai_generated/summary_output.txt"):
    logger.info(f"📄 Summarizing file: {file_path}")
    raw_text = extract_text_from_file(file_path)
    final_summary = summarize_text(raw_text)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, "w") as f:
        f.write(final_summary)

    logger.info(f"✅ Summary saved: {save_path}")
    return final_summary
