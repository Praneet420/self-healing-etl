"""
mode_controller.py
System mode controller for global toggles:
- Reviewer Agent (on/off)
- Debug Mode
- Student vs Expert Mode

Used by:
- UI (streamlit)
- CLI or pipelines (as importable state)

Author: Praneet Patnaik
"""

# Global State Flags
REVIEWER_ENABLED = False
DEBUG_MODE = True
USER_MODE = "student"  # Options: "student", "expert"

def enable_reviewer():
    global REVIEWER_ENABLED
    REVIEWER_ENABLED = True

def disable_reviewer():
    global REVIEWER_ENABLED
    REVIEWER_ENABLED = False

def is_reviewer_enabled() -> bool:
    return REVIEWER_ENABLED

def toggle_debug(on: bool = True):
    global DEBUG_MODE
    DEBUG_MODE = on

def is_debug_mode() -> bool:
    return DEBUG_MODE

def set_user_mode(mode: str):
    global USER_MODE
    if mode in ["student", "expert"]:
        USER_MODE = mode

def get_user_mode() -> str:
    return USER_MODE
