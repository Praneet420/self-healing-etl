"""
health_notifier.py
Monitors and notifies system health status during and after pipeline execution.

- Logs health events
- Sends alerts (can integrate with Discord, Email, PagerDuty)
- Used by orchestrator and fallback manager to inform UI/dashboard

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import json
import logging
import os
from datetime import datetime

logger = logging.getLogger("HealthNotifier")
logging.basicConfig(level=logging.INFO)

HEALTH_LOG_FILE = "data/logs/dev/health_status.json"
UI_ALERT_FILE = "data/logs/dev/ui_notifications.json"

def notify_health_status(success: bool, message: str = ""):
    """
    Logs system health status and generates a UI-friendly notification entry.
    """
    os.makedirs(os.path.dirname(HEALTH_LOG_FILE), exist_ok=True)

    status_record = {
        "timestamp": str(datetime.now()),
        "status": "healthy" if success else "unhealthy",
        "message": message or ("ETL pipeline completed successfully" if success else "Pipeline encountered an error"),
        "code": 200 if success else 500
    }

    # Append to full health log
    history = []
    if os.path.exists(HEALTH_LOG_FILE):
        with open(HEALTH_LOG_FILE, "r") as f:
            history = json.load(f)

    history.append(status_record)
    with open(HEALTH_LOG_FILE, "w") as f:
        json.dump(history, f, indent=2)

    logger.info(f"📡 Health status: {status_record['status']} → {status_record['message']}")

    # Also push to UI alert queue
    push_ui_notification(status_record)


def push_ui_notification(entry: dict):
    """
    Stores a notification object for UI components to pull.
    Could also be extended to:
    - Discord Webhook
    - Email Alerts
    - Telegram/PagerDuty/Slack integrations
    """
    alerts = []
    if os.path.exists(UI_ALERT_FILE):
        with open(UI_ALERT_FILE, "r") as f:
            alerts = json.load(f)

    alerts.append({
        "time": entry["timestamp"],
        "type": "success" if entry["code"] == 200 else "error",
        "text": entry["message"]
    })

    with open(UI_ALERT_FILE, "w") as f:
        json.dump(alerts[-20:], f, indent=2)  # Keep last 20 alerts
