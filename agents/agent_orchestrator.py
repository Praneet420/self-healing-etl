"""
agent_orchestrator.py
Multi-agent orchestrator that routes tasks to the appropriate AI persona.

Agents:
- ScholarBot         → literature insights
- ThesisEditor       → formal writing enhancement
- MetricAnalyst      → ML metrics and trust monitoring
- SystemArchitect    → pipeline design advice

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import logging
from agents.scholar_bot import analyze_paper
from agents.metric_analyst import generate_report
from agents.thesis_editor import polish_text
from agents.system_architect import suggest_improvements

logger = logging.getLogger("AgentOrchestrator")
logging.basicConfig(level=logging.INFO)

def dispatch(task_type: str, payload=None) -> str:
    """
    Central dispatcher to route requests to the correct agent.

    Args:
        task_type (str): Type of task (literature, edit, metric, architecture)
        payload: Input data (text, file path, etc.)

    Returns:
        str: Agent's response
    """
    logger.info(f"🧠 Dispatching task: {task_type}")

    if task_type == "literature":
        return analyze_paper(payload)

    elif task_type == "edit":
        return polish_text(payload)

    elif task_type == "metrics":
        return generate_report()

    elif task_type == "architecture":
        return suggest_improvements(payload or [])

    else:
        logger.warning("Unknown task type requested.")
        return "❓ Unknown task. Valid options: literature, edit, metrics, architecture."
