# 1. Data Engineering

## What Is It?

Data engineering is the foundation of any ML system. It's the process of collecting, cleaning, validating, and storing data so it's ready for feature computation and model training.

## Why It Matters
>
> "Garbage in, garbage out" — if your data pipeline is unreliable, every downstream component fails.

In a hedge fund, market data must be:

- **Complete**: No missing trading days or tickers
- **Accurate**: Prices adjusted for splits and dividends
- **Timely**: Available before the market opens for daily models

## How We Implement It

### Data Sources

| Source | Type | Frequency | Use |
|--------|------|-----------|-----|
| yfinance | OHLCV | Daily | Price features |
| News APIs | Text | Real-time | Sentiment scores |
| SEC EDGAR | Filings | Quarterly | Fundamental data |

### Validation Pipeline

We validate every data batch using schema checks:

1. **Null checks** — No missing critical fields
2. **Range checks** — Prices must be positive, volume non-negative
3. **Consistency** — High ≥ Low for every candle
4. **Deduplication** — No duplicate (ticker, date) pairs

### Code Reference

See [`src/data_ingestion/market_data.py`](../src/data_ingestion/market_data.py) for the full implementation.

---
*Author: Ram Chandra Chintala*
