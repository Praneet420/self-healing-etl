"""
test_plugin_model.py
Unit test for SamplePluginModel from plugins.

Author: Praneet Patnaik
"""

import unittest
from ml.plugins.sample_plugin_model import SamplePluginModel

class TestSamplePluginModel(unittest.TestCase):
    def setUp(self):
        self.model = SamplePluginModel()
        self.model.load()

    def test_prediction_format(self):
        input_data = [[0.2, 0.5, 0.8]]
        result = self.model.predict(input_data)
        self.assertIn("prediction", result)
        self.assertIn("confidence", result)
        self.assertTrue(0 <= result["confidence"] <= 1)

    def test_explanation(self):
        result = self.model.explain([[0.3, 0.6]])
        self.assertIn("top_feature", result)
