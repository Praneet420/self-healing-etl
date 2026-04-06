"""
literature_mapper.py
Maps extracted citations to thesis objectives, sections, and topics.

Cross-references:
- Keywords from citations or BibTeX entries
- Thesis chapters / objectives (defined in config)

Outputs:
- Matching structure map: which references support which thesis part

Author: Praneet Patnaik
"""

import json
import os
import logging
from collections import defaultdict
from difflib import SequenceMatcher

logger = logging.getLogger("LiteratureMapper")
logging.basicConfig(level=logging.INFO)

CITATION_FILE = "documents/ai_generated/citation_list.json"
THESIS_SECTIONS = {
    "Introduction": ["background", "context", "motivation", "problem statement"],
    "Literature Review": ["schema drift", "anomaly detection", "reinforcement learning", "etl pipelines", "opa compliance"],
    "Methodology": ["ppo", "agent", "scheduler", "self-healing", "pipeline orchestration"],
    "Evaluation": ["benchmarking", "metrics", "MTTR", "compliance score"],
    "Conclusion": ["results", "impact", "future work"]
}
OUTPUT_MAP = "documents/ai_generated/literature_section_map.json"

def match_keywords(reference: str, keywords: list) -> float:
    """
    Scores similarity between reference text and each keyword.
    Returns max match score.
    """
    return max([SequenceMatcher(None, reference.lower(), kw.lower()).ratio() for kw in keywords])

def map_literature():
    if not os.path.exists(CITATION_FILE):
        logger.warning("Citation file not found. Run citation_extractor first.")
        return {}

    with open(CITATION_FILE, "r") as f:
        citations = json.load(f)

    section_map = defaultdict(list)

    for ref in citations:
        for section, keywords in THESIS_SECTIONS.items():
            score = match_keywords(str(ref), keywords)
            if score > 0.6:  # Soft threshold
                section_map[section].append(ref)

    with open(OUTPUT_MAP, "w") as f:
        json.dump(section_map, f, indent=2)

    logger.info(f"📚 Literature mapped to thesis → saved to: {OUTPUT_MAP}")
    return section_map
