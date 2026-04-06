"""
test_fault_injection.py
Chaos test to simulate schema drift and test fallback logic.

Author: Praneet Patnaik
"""

import unittest
import random
from pipeline.utils.fallback_manager import handle_failure

class TestFaultInjection(unittest.TestCase):
    def test_schema_drift_simulation(self):
        fake_error = {
            "type": "schema_drift",
            "column": "revenue",
            "expected_type": "float",
            "received_type": random.choice(["str", "int", "object"])
        }
        response = handle_failure(fake_error)
        self.assertIn("action", response)
        self.assertIn("fallback", response["action"])
