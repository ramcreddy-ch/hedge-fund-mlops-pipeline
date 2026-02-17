# 2. Feature Engineering

## What Is It?

Feature engineering transforms raw data into predictive signals that ML models can learn from. In quantitative finance, this means computing technical indicators, statistical measures, and alternative data signals.

## Why It Matters
>
> Features are the single biggest lever for model performance. A great model with bad features will always lose to a mediocre model with excellent features.

## Feature Categories (40+ features)

### Momentum (8 features)

- **RSI**: Measures overbought/oversold conditions (0-100 scale)
- **MACD**: Trend momentum via moving average convergence
- **Stochastic Oscillator**: Price position within recent range
- **Rate of Change**: Percentage price change over periods

### Trend (8 features)

- **SMA Crossovers**: Golden cross (bullish) / Death cross (bearish)
- **ADX**: Trend strength (>25 = strong trend)
- **Price vs. MA**: Is current price above/below moving averages?

### Volatility (6 features)

- **Bollinger Bands**: Envelope showing 2σ around price
- **ATR**: Average True Range for position sizing
- **Historical Volatility**: Annualized rolling standard deviation

### Volume (4 features)

- **OBV**: On-Balance Volume for flow direction
- **Volume Ratio**: Current vs. average volume (surge detection)

### Mean Reversion (4 features)

- **Z-Score**: How far price is from the mean in standard deviations
- **Distance from MA**: Percentage gap from moving averages

## Feature Store Integration

In production, features are stored in **Feast** with two stores:

- **Online Store** (Redis): Sub-millisecond retrieval for serving
- **Offline Store** (PostgreSQL): Full history for training

### Code Reference

See [`src/feature_store/feature_pipeline.py`](../src/feature_store/feature_pipeline.py)

---
*Author: Ram Chandra Chintala*
