"""
Unit Tests for Model Training

Author: Ram Chandra Chintala
"""

import pytest
import numpy as np
from src.training.train import AlphaModelTrainer


class TestAlphaModelTrainer:

    def test_validate_against_baseline_pass(self):
        trainer = AlphaModelTrainer()
        metrics = {"accuracy": 0.60}
        assert trainer.validate_against_baseline(metrics, baseline_accuracy=0.50) is True

    def test_validate_against_baseline_fail(self):
        trainer = AlphaModelTrainer()
        metrics = {"accuracy": 0.45}
        assert trainer.validate_against_baseline(metrics, baseline_accuracy=0.50) is False
