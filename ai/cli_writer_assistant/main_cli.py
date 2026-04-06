"""
main_cli.py
Command-line interface for interacting with the thesis AI writer.

Features:
- Generate thesis content by topic
- Rephrase or beautify existing text
- Save content to drafts folder
- Toggle between formal and informal modes

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import argparse
from ai.writer_core.auto_drafter import draft_paragraph
from ai.writer_core.sentence_rephraser import rephrase
from ai.writer_core.grammar_beautifier import beautify
from ai.writer_core.formatting_engine import format_paragraph
import os
import logging
from datetime import datetime

logger = logging.getLogger("CLIWriter")
logging.basicConfig(level=logging.INFO)

DRAFTS_DIR = "documents/thesis_drafts/"

def save_to_file(content: str, section: str):
    os.makedirs(DRAFTS_DIR, exist_ok=True)
    filename = os.path.join(DRAFTS_DIR, f"{section}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
    with open(filename, "w") as f:
        f.write(content)
    logger.info("Content saved to: %s", filename)

def main():
    parser = argparse.ArgumentParser(description="Thesis AI Writer CLI Assistant")
    parser.add_argument("--mode", choices=["draft", "rephrase", "beautify"], required=True, help="Task mode")
    parser.add_argument("--text", type=str, help="Text input (for rephrase or beautify)")
    parser.add_argument("--topic", type=str, help="Topic to draft paragraph on")
    parser.add_argument("--section", type=str, default="general", help="Section label for saving")

    args = parser.parse_args()

    if args.mode == "draft":
        if not args.topic:
            print("Error: --topic is required for drafting mode.")
            return
        result = draft_paragraph(topic=args.topic)
    elif args.mode == "rephrase":
        if not args.text:
            print("Error: --text is required for rephrase mode.")
            return
        result = rephrase(args.text)
    elif args.mode == "beautify":
        if not args.text:
            print("Error: --text is required for beautify mode.")
            return
        result = beautify(args.text)
    else:
        result = "Invalid mode."

    print("\nOutput:\n", result)
    save_to_file(result, args.section)

if __name__ == "__main__":
    main()
