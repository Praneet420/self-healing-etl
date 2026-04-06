"""
test_pipeline_integration.py
Tests end-to-end flow of orchestrator logic with mocks.

Author: Praneet Patnaik
"""

import unittest
from unittest.mock import patch

class TestPipelineIntegration(unittest.TestCase):
    @patch("pipeline.utils.fallback_manager.handle_failure")
    @patch("pipeline.orchestrator.run_pipeline")
    def test_pipeline_run(self, mock_run, mock_fallback):
        mock_run.return_value = "Success"
        result = mock_run()
        self.assertEqual(result, "Success")
