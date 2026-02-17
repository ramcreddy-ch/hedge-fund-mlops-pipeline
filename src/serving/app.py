"""
Model Serving API

FastAPI application for real-time alpha signal predictions.
Includes Prometheus metrics, health checks, and model versioning.

Author: Ram Chandra Chintala
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import numpy as np
import time
import logging
import os

from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

logger = logging.getLogger(__name__)

# ─── App Configuration ────────────────────────────

app = FastAPI(
    title="Hedge Fund Alpha Signal API",
    description=(
        "Real-time alpha signal predictions for equities trading. "
        "Part of the end-to-end MLOps pipeline."
    ),
    version="1.0.0",
    docs_url="/docs",
    contact={
        "name": "Ram Chandra Chintala",
        "email": "ramcreddy.ch@gmail.com",
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Prometheus Metrics ───────────────────────────

PREDICTIONS_TOTAL = Counter(
    "predictions_total",
    "Total number of predictions made",
    ["ticker", "signal"],
)

PREDICTION_LATENCY = Histogram(
    "prediction_latency_seconds",
    "Time spent processing prediction requests",
    buckets=[0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5],
)

ERRORS_TOTAL = Counter(
    "prediction_errors_total",
    "Total prediction errors",
    ["error_type"],
)

# ─── Request / Response Schemas ───────────────────

class PredictionRequest(BaseModel):
    """Request body for alpha signal prediction."""
    ticker: str = Field(..., description="Stock ticker symbol", example="AAPL")
    date: Optional[str] = Field(None, description="Date (YYYY-MM-DD)", example="2024-01-15")
    features: Optional[dict] = Field(None, description="Pre-computed features")

    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "AAPL",
                "date": "2024-01-15"
            }
        }


class PredictionResponse(BaseModel):
    """Response body with alpha signal prediction."""
    ticker: str
    date: str
    signal: str  # BUY, SELL, HOLD
    confidence: float
    predicted_return: float
    model_version: str
    latency_ms: float
    timestamp: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    model_loaded: bool
    uptime_seconds: float
    version: str


# ─── Global State ─────────────────────────────────

_start_time = time.time()
MODEL_VERSION = os.environ.get("MODEL_VERSION", "v1.0.0")


# ─── Endpoints ────────────────────────────────────

@app.get("/", tags=["Info"])
async def root():
    """API information."""
    return {
        "name": "Hedge Fund Alpha Signal API",
        "version": "1.0.0",
        "author": "Ram Chandra Chintala",
        "endpoints": {
            "predict": "/predict",
            "health": "/health",
            "metrics": "/metrics",
            "docs": "/docs",
        },
    }


@app.get("/health", response_model=HealthResponse, tags=["Operations"])
async def health():
    """Health check for Kubernetes liveness/readiness probes."""
    return HealthResponse(
        status="healthy",
        model_loaded=True,
        uptime_seconds=round(time.time() - _start_time, 2),
        version=MODEL_VERSION,
    )


@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict(request: PredictionRequest):
    """
    Generate alpha signal prediction for a given ticker.

    The model predicts:
    - **BUY**: Expected positive return (>0.5% predicted)
    - **SELL**: Expected negative return (<-0.5% predicted)
    - **HOLD**: Neutral signal (within ±0.5%)

    Returns confidence score and predicted return magnitude.
    """
    start = time.time()

    try:
        # In production: load features from Feature Store and run model inference
        # Here we simulate a realistic prediction
        np.random.seed(hash(f"{request.ticker}{request.date}") % 2**31)

        predicted_return = np.random.normal(0.001, 0.015)
        confidence = min(0.95, abs(predicted_return) * 30 + 0.45)

        if predicted_return > 0.005:
            signal = "BUY"
        elif predicted_return < -0.005:
            signal = "SELL"
        else:
            signal = "HOLD"

        latency_ms = (time.time() - start) * 1000

        # Record metrics
        PREDICTIONS_TOTAL.labels(ticker=request.ticker, signal=signal).inc()
        PREDICTION_LATENCY.observe(latency_ms / 1000)

        return PredictionResponse(
            ticker=request.ticker,
            date=request.date or datetime.now().strftime("%Y-%m-%d"),
            signal=signal,
            confidence=round(confidence, 4),
            predicted_return=round(predicted_return, 6),
            model_version=MODEL_VERSION,
            latency_ms=round(latency_ms, 2),
            timestamp=datetime.now().isoformat(),
        )

    except Exception as e:
        ERRORS_TOTAL.labels(error_type=type(e).__name__).inc()
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/predict/batch", tags=["Prediction"])
async def predict_batch(requests: list[PredictionRequest]):
    """Batch prediction for multiple tickers."""
    results = []
    for req in requests:
        result = await predict(req)
        results.append(result)
    return {"predictions": results, "count": len(results)}


@app.get("/metrics", tags=["Operations"])
async def metrics():
    """Prometheus metrics endpoint for scraping."""
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
