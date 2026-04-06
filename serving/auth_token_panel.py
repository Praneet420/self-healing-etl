"""
auth_token_panel.py
Simulates token control interface for serving API.

For dev/test use — replace with real OAuth/JWT in production.

Author: Praneet Patnaik
"""

DUMMY_TOKEN = "test-token"

def get_token():
    return DUMMY_TOKEN

def verify_token(token: str) -> bool:
    return token == DUMMY_TOKEN
