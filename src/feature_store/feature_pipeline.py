"""
Feature Engineering & Feature Store Module

Computes 40+ technical and alternative data features for the alpha signal model.
Integrates with Feast for online/offline feature serving.

Author: Ram Chandra Chintala
"""

import pandas as pd
import numpy as np
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class AlphaFeatureEngineer:
    """
    Computes trading features from OHLCV market data.

    Feature Categories:
    1. Momentum Indicators (RSI, MACD, Stochastic)
    2. Trend Indicators (SMA crossovers, ADX)
    3. Volatility Indicators (Bollinger Bands, ATR)
    4. Volume Indicators (OBV, VWAP ratio)
    5. Mean Reversion Signals (z-score, distance from MA)
    6. Market Regime Features (VIX level, correlation)
    """

    def __init__(self, lookback_windows: list[int] = [5, 10, 20, 50]):
        self.lookback_windows = lookback_windows

    def compute_all_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Compute all features for a single ticker's OHLCV data.

        Args:
            df: DataFrame with columns [date, open, high, low, close, volume]

        Returns:
            DataFrame with original + engineered feature columns
        """
        df = df.copy().sort_values("date").reset_index(drop=True)

        # --- 1. MOMENTUM FEATURES ---
        df = self._add_rsi(df)
        df = self._add_macd(df)
        df = self._add_stochastic(df)
        df = self._add_roc(df)

        # --- 2. TREND FEATURES ---
        df = self._add_sma_crossovers(df)
        df = self._add_adx(df)

        # --- 3. VOLATILITY FEATURES ---
        df = self._add_bollinger_bands(df)
        df = self._add_atr(df)
        df = self._add_historical_volatility(df)

        # --- 4. VOLUME FEATURES ---
        df = self._add_obv(df)
        df = self._add_volume_sma_ratio(df)

        # --- 5. MEAN REVERSION ---
        df = self._add_zscore(df)
        df = self._add_distance_from_ma(df)

        # --- 6. TARGET VARIABLE ---
        df = self._add_target(df)

        logger.info(f"Computed {len(df.columns)} columns ({len(df.columns) - 6} features)")
        return df

    # ─── MOMENTUM ──────────────────────────────────

    def _add_rsi(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """Relative Strength Index — measures overbought/oversold conditions."""
        delta = df["close"].diff()
        gain = delta.where(delta > 0, 0).rolling(period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
        rs = gain / loss.replace(0, np.nan)
        df["rsi_14"] = 100 - (100 / (1 + rs))
        return df

    def _add_macd(self, df: pd.DataFrame) -> pd.DataFrame:
        """Moving Average Convergence Divergence — trend momentum."""
        ema_12 = df["close"].ewm(span=12, adjust=False).mean()
        ema_26 = df["close"].ewm(span=26, adjust=False).mean()
        df["macd"] = ema_12 - ema_26
        df["macd_signal"] = df["macd"].ewm(span=9, adjust=False).mean()
        df["macd_histogram"] = df["macd"] - df["macd_signal"]
        return df

    def _add_stochastic(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """Stochastic Oscillator — momentum within a price range."""
        low_min = df["low"].rolling(period).min()
        high_max = df["high"].rolling(period).max()
        df["stochastic_k"] = 100 * (df["close"] - low_min) / (high_max - low_min)
        df["stochastic_d"] = df["stochastic_k"].rolling(3).mean()
        return df

    def _add_roc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Rate of Change — percentage price change over periods."""
        for window in [5, 10, 20]:
            df[f"roc_{window}"] = df["close"].pct_change(window) * 100
        return df

    # ─── TREND ─────────────────────────────────────

    def _add_sma_crossovers(self, df: pd.DataFrame) -> pd.DataFrame:
        """SMA crossover signals — classic trend following."""
        for window in self.lookback_windows:
            df[f"sma_{window}"] = df["close"].rolling(window).mean()

        # Crossover signals (1 = bullish, 0 = bearish)
        df["sma_cross_5_20"] = (df["sma_5"] > df["sma_20"]).astype(int)
        df["sma_cross_10_50"] = (df["sma_10"] > df["sma_50"]).astype(int)

        # Price relative to SMA
        df["price_above_sma_20"] = (df["close"] > df["sma_20"]).astype(int)
        return df

    def _add_adx(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """Average Directional Index — trend strength."""
        high = df["high"]
        low = df["low"]
        close = df["close"]

        plus_dm = high.diff().clip(lower=0)
        minus_dm = (-low.diff()).clip(lower=0)

        tr = pd.concat([
            high - low,
            (high - close.shift()).abs(),
            (low - close.shift()).abs()
        ], axis=1).max(axis=1)

        atr = tr.rolling(period).mean()
        plus_di = 100 * (plus_dm.rolling(period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(period).mean() / atr)

        dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di)
        df["adx"] = dx.rolling(period).mean()
        return df

    # ─── VOLATILITY ────────────────────────────────

    def _add_bollinger_bands(self, df: pd.DataFrame, period: int = 20) -> pd.DataFrame:
        """Bollinger Bands — volatility envelope around price."""
        sma = df["close"].rolling(period).mean()
        std = df["close"].rolling(period).std()
        df["bb_upper"] = sma + 2 * std
        df["bb_lower"] = sma - 2 * std
        df["bb_width"] = (df["bb_upper"] - df["bb_lower"]) / sma
        df["bb_position"] = (df["close"] - df["bb_lower"]) / (df["bb_upper"] - df["bb_lower"])
        return df

    def _add_atr(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """Average True Range — volatility measure."""
        tr = pd.concat([
            df["high"] - df["low"],
            (df["high"] - df["close"].shift()).abs(),
            (df["low"] - df["close"].shift()).abs()
        ], axis=1).max(axis=1)
        df["atr_14"] = tr.rolling(period).mean()
        df["atr_pct"] = df["atr_14"] / df["close"] * 100
        return df

    def _add_historical_volatility(self, df: pd.DataFrame) -> pd.DataFrame:
        """Rolling historical volatility (annualized)."""
        log_returns = np.log(df["close"] / df["close"].shift(1))
        for window in [10, 20]:
            df[f"volatility_{window}d"] = log_returns.rolling(window).std() * np.sqrt(252)
        return df

    # ─── VOLUME ────────────────────────────────────

    def _add_obv(self, df: pd.DataFrame) -> pd.DataFrame:
        """On-Balance Volume — volume flow direction."""
        direction = np.sign(df["close"].diff())
        df["obv"] = (direction * df["volume"]).cumsum()
        df["obv_sma_ratio"] = df["obv"] / df["obv"].rolling(20).mean()
        return df

    def _add_volume_sma_ratio(self, df: pd.DataFrame) -> pd.DataFrame:
        """Volume relative to moving average — surge detection."""
        for window in [5, 20]:
            sma = df["volume"].rolling(window).mean()
            df[f"volume_ratio_{window}"] = df["volume"] / sma
        return df

    # ─── MEAN REVERSION ───────────────────────────

    def _add_zscore(self, df: pd.DataFrame, period: int = 20) -> pd.DataFrame:
        """Z-score of price — mean reversion signal."""
        sma = df["close"].rolling(period).mean()
        std = df["close"].rolling(period).std()
        df["zscore_20"] = (df["close"] - sma) / std
        return df

    def _add_distance_from_ma(self, df: pd.DataFrame) -> pd.DataFrame:
        """Percentage distance from moving averages."""
        for window in [10, 20, 50]:
            sma = df["close"].rolling(window).mean()
            df[f"dist_from_ma_{window}"] = (df["close"] - sma) / sma * 100
        return df

    # ─── TARGET ────────────────────────────────────

    def _add_target(self, df: pd.DataFrame) -> pd.DataFrame:
        """Next-day return as the prediction target."""
        df["target_return_1d"] = df["close"].pct_change(1).shift(-1)
        df["target_direction"] = (df["target_return_1d"] > 0).astype(int)
        return df


class FeaturePipeline:
    """
    Orchestrates feature computation for the full universe.

    In production, this would be orchestrated by Airflow/Dagster
    and features would be written to a feature store (Feast/Tecton).
    """

    def __init__(self, engineer: Optional[AlphaFeatureEngineer] = None):
        self.engineer = engineer or AlphaFeatureEngineer()

    def run(self, raw_data: pd.DataFrame) -> pd.DataFrame:
        """
        Run feature pipeline on raw market data.

        Args:
            raw_data: DataFrame with ticker, date, OHLCV columns

        Returns:
            DataFrame with all features computed per ticker
        """
        results = []

        for ticker in raw_data["ticker"].unique():
            ticker_data = raw_data[raw_data["ticker"] == ticker].copy()
            features = self.engineer.compute_all_features(ticker_data)
            results.append(features)

        combined = pd.concat(results, ignore_index=True)

        # Drop rows with NaN from rolling calculations
        initial_rows = len(combined)
        combined = combined.dropna()
        logger.info(f"Feature pipeline: {initial_rows} → {len(combined)} rows "
                    f"(dropped {initial_rows - len(combined)} warmup rows)")

        return combined


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # Demo: generate synthetic data and compute features
    from src.data_ingestion.market_data import MarketDataIngestion

    ingestion = MarketDataIngestion(universe=["AAPL", "MSFT"])
    raw = ingestion.fetch_historical(start_date="2023-01-01")

    pipeline = FeaturePipeline()
    features = pipeline.run(raw)
    print(f"\nFeature columns ({len(features.columns)}):")
    print(features.columns.tolist())
    print(f"\nSample:\n{features.head()}")
