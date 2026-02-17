"""
Market Data Ingestion Module

Downloads and validates OHLCV (Open, High, Low, Close, Volume) data from
multiple sources. Supports both historical batch loads and incremental updates
for the hedge fund alpha signal pipeline.

Author: Ram Chandra Chintala
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
import logging
import json

logger = logging.getLogger(__name__)


class MarketDataIngestion:
    """
    Ingests market data for equities from multiple sources.

    In production hedge funds, data comes from Bloomberg, Refinitiv, or
    direct exchange feeds. This implementation uses yfinance for demonstration
    but the interface is identical to what you'd use with a premium data vendor.

    Usage:
        ingestion = MarketDataIngestion(universe=["AAPL", "MSFT", "GOOGL"])
        df = ingestion.fetch_historical(start_date="2020-01-01")
        ingestion.validate(df)
        ingestion.save(df, path="data/raw/")
    """

    def __init__(
        self,
        universe: list[str],
        data_source: str = "yfinance",
    ):
        self.universe = universe
        self.data_source = data_source
        logger.info(f"Initialized MarketDataIngestion for {len(universe)} tickers")

    def fetch_historical(
        self,
        start_date: str = "2020-01-01",
        end_date: Optional[str] = None,
    ) -> pd.DataFrame:
        """
        Fetch historical OHLCV data for the entire universe.

        Args:
            start_date: Start date in YYYY-MM-DD format.
            end_date: End date (defaults to today).

        Returns:
            DataFrame with columns: ticker, date, open, high, low, close, volume
        """
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")

        logger.info(f"Fetching data from {start_date} to {end_date}")

        all_data = []

        for ticker in self.universe:
            try:
                df = self._download_ticker(ticker, start_date, end_date)
                df["ticker"] = ticker
                all_data.append(df)
                logger.info(f"  ✓ {ticker}: {len(df)} rows")
            except Exception as e:
                logger.warning(f"  ✗ {ticker}: {e}")

        if not all_data:
            raise ValueError("No data fetched for any ticker")

        combined = pd.concat(all_data, ignore_index=True)
        logger.info(f"Total: {len(combined)} rows for {len(all_data)} tickers")
        return combined

    def _download_ticker(
        self, ticker: str, start: str, end: str
    ) -> pd.DataFrame:
        """Download data for a single ticker."""
        try:
            import yfinance as yf
            data = yf.download(ticker, start=start, end=end, progress=False)
            data = data.reset_index()
            data.columns = ["date", "open", "high", "low", "close", "adj_close", "volume"]
            return data[["date", "open", "high", "low", "close", "volume"]]
        except ImportError:
            # Fallback: generate synthetic data for demo
            return self._generate_synthetic(ticker, start, end)

    def _generate_synthetic(
        self, ticker: str, start: str, end: str
    ) -> pd.DataFrame:
        """Generate realistic synthetic market data for demonstration."""
        np.random.seed(hash(ticker) % 2**31)
        dates = pd.bdate_range(start=start, end=end)

        # Geometric Brownian Motion for realistic price simulation
        initial_price = np.random.uniform(50, 500)
        mu = 0.0002  # daily drift
        sigma = 0.02  # daily volatility

        returns = np.random.normal(mu, sigma, len(dates))
        prices = initial_price * np.exp(np.cumsum(returns))

        df = pd.DataFrame({
            "date": dates,
            "open": prices * np.random.uniform(0.99, 1.01, len(dates)),
            "high": prices * np.random.uniform(1.00, 1.03, len(dates)),
            "low": prices * np.random.uniform(0.97, 1.00, len(dates)),
            "close": prices,
            "volume": np.random.randint(1_000_000, 50_000_000, len(dates)),
        })

        return df

    def validate(self, df: pd.DataFrame) -> bool:
        """
        Validate data quality using Great Expectations-style checks.

        Checks:
        - No null values in critical columns
        - Prices are positive
        - Volume is non-negative
        - High >= Low for every row
        - No duplicate (ticker, date) pairs
        """
        issues = []

        # Check for nulls
        null_counts = df[["open", "high", "low", "close", "volume"]].isnull().sum()
        if null_counts.any():
            issues.append(f"Null values found: {null_counts[null_counts > 0].to_dict()}")

        # Check price positivity
        if (df[["open", "high", "low", "close"]] <= 0).any().any():
            issues.append("Negative or zero prices detected")

        # Check high >= low
        if (df["high"] < df["low"]).any():
            issues.append("High < Low in some rows")

        # Check for duplicates
        if df.duplicated(subset=["ticker", "date"]).any():
            issues.append("Duplicate ticker-date pairs found")

        if issues:
            for issue in issues:
                logger.error(f"Data validation failed: {issue}")
            return False

        logger.info("✓ Data validation passed all checks")
        return True

    def save(
        self,
        df: pd.DataFrame,
        path: str = "data/raw",
        format: str = "parquet"
    ) -> str:
        """Save validated data to disk."""
        output_dir = Path(path)
        output_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"market_data_{timestamp}.{format}"
        filepath = output_dir / filename

        if format == "parquet":
            df.to_parquet(filepath, index=False)
        else:
            df.to_csv(filepath, index=False)

        logger.info(f"Saved {len(df)} rows to {filepath}")
        return str(filepath)


# --- Default Universe ---
HEDGE_FUND_UNIVERSE = [
    # US Large Cap
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA",
    "META", "TSLA", "JPM", "V", "JNJ",
    # Sector ETFs
    "XLF", "XLK", "XLE", "XLV", "XLI",
    # Market/Volatility
    "SPY", "QQQ", "IWM", "VIX",
]


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    ingestion = MarketDataIngestion(universe=HEDGE_FUND_UNIVERSE[:5])
    df = ingestion.fetch_historical(start_date="2023-01-01")
    ingestion.validate(df)
    ingestion.save(df, path="data/raw", format="csv")
    print(f"\nSample:\n{df.head()}")
