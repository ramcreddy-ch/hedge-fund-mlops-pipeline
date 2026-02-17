"""
Unit Tests for Feature Engineering

Author: Ram Chandra Chintala
"""

import pytest
import pandas as pd
import numpy as np
from src.feature_store.feature_pipeline import AlphaFeatureEngineer


@pytest.fixture
def sample_ohlcv():
    """Generate 100 days of synthetic OHLCV data."""
    np.random.seed(42)
    n = 100
    dates = pd.bdate_range("2023-01-01", periods=n)
    prices = 100 + np.cumsum(np.random.randn(n) * 2)

    return pd.DataFrame({
        "date": dates,
        "open": prices * np.random.uniform(0.99, 1.01, n),
        "high": prices * np.random.uniform(1.00, 1.02, n),
        "low": prices * np.random.uniform(0.98, 1.00, n),
        "close": prices,
        "volume": np.random.randint(1_000_000, 10_000_000, n),
    })


@pytest.fixture
def engineer():
    return AlphaFeatureEngineer()


class TestAlphaFeatureEngineer:

    def test_compute_all_features_returns_dataframe(self, engineer, sample_ohlcv):
        result = engineer.compute_all_features(sample_ohlcv)
        assert isinstance(result, pd.DataFrame)

    def test_feature_count_exceeds_30(self, engineer, sample_ohlcv):
        result = engineer.compute_all_features(sample_ohlcv)
        # Should have 6 original + 30+ engineered features
        assert len(result.columns) > 30

    def test_rsi_range(self, engineer, sample_ohlcv):
        result = engineer.compute_all_features(sample_ohlcv)
        rsi_valid = result["rsi_14"].dropna()
        assert rsi_valid.min() >= 0 and rsi_valid.max() <= 100

    def test_macd_computed(self, engineer, sample_ohlcv):
        result = engineer.compute_all_features(sample_ohlcv)
        assert "macd" in result.columns
        assert "macd_signal" in result.columns
        assert "macd_histogram" in result.columns

    def test_bollinger_band_width_positive(self, engineer, sample_ohlcv):
        result = engineer.compute_all_features(sample_ohlcv)
        bb_valid = result["bb_width"].dropna()
        assert (bb_valid >= 0).all()

    def test_target_column_created(self, engineer, sample_ohlcv):
        result = engineer.compute_all_features(sample_ohlcv)
        assert "target_return_1d" in result.columns
        assert "target_direction" in result.columns

    def test_no_inf_values(self, engineer, sample_ohlcv):
        result = engineer.compute_all_features(sample_ohlcv)
        numeric = result.select_dtypes(include=[np.number])
        assert not np.isinf(numeric.values).any()
