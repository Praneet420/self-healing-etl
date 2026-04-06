"""
citation_extractor.py
Extracts inline references, DOIs, and BibTeX-style citations from various sources.

Supported formats:
- .pdf: scanned using PyPDF2
- .md / .txt: regex extraction
- .bib: key-value parsing
- .docx: paragraph-level scan

Output:
- JSON list of detected citations
- Reference metadata (DOI, author, title, year if found)

Author: Praneet Patnaik
"""

import os
import re
import logging
import json
from typing import List
from PyPDF2 import PdfReader
from docx import Document

logger = logging.getLogger("CitationExtractor")
logging.basicConfig(level=logging.INFO)

OUTPUT_PATH = "documents/ai_generated/citation_list.json"

def extract_from_pdf(path: str) -> List[str]:
    reader = PdfReader(path)
    text = "\n".join([page.extract_text() for page in reader.pages if page.extract_text()])
    return extract_from_text(text)

def extract_from_docx(path: str) -> List[str]:
    doc = Document(path)
    text = "\n".join([para.text for para in doc.paragraphs])
    return extract_from_text(text)

def extract_from_txt(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8") as f:
        return extract_from_text(f.read())

def extract_from_bib(path: str) -> List[str]:
    entries = []
    with open(path, "r", encoding="utf-8") as f:
        entry = {}
        for line in f:
            line = line.strip()
            if line.startswith("@"):
                if entry:
                    entries.append(entry)
                    entry = {}
                entry['type'] = line.split("{")[0].strip("@")
                entry['key'] = line.split("{")[1].split(",")[0]
            elif "=" in line:
                k, v = line.split("=", 1)
                entry[k.strip()] = v.strip().strip("{},\"")
        if entry:
            entries.append(entry)
    return entries

def extract_from_text(text: str) -> List[str]:
    citations = []

    # APA-style (Author, Year)
    apa = re.findall(r"\(([A-Za-z]+, \d{4})\)", text)

    # IEEE-style [1], [2]
    ieee = re.findall(r"\[\d{1,3}\]", text)

    # DOIs
    dois = re.findall(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+", text, re.IGNORECASE)

    # Bib-style keys
    bib_like = re.findall(r"\[@?(\w+):(\d{4})\]", text)

    # Merge
    citations.extend(apa)
    citations.extend(ieee)
    citations.extend(dois)
    citations.extend(["{} ({})".format(k, y) for k, y in bib_like])

    return list(set(citations))

def extract_citations(file_path: str):
    ext = file_path.lower().split(".")[-1]

    logger.info(f"🔍 Extracting citations from: {file_path}")
    if ext == "pdf":
        results = extract_from_pdf(file_path)
    elif ext == "docx":
        results = extract_from_docx(file_path)
    elif ext in ["txt", "md"]:
        results = extract_from_txt(file_path)
    elif ext == "bib":
        results = extract_from_bib(file_path)
    else:
        logger.warning("Unsupported format.")
        return []

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(results, f, indent=2)

    logger.info(f"✅ Extracted {len(results)} citations → saved to: {OUTPUT_PATH}")
    return results
