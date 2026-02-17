"""
Unit Tests for Model Serving API

Author: Ram Chandra Chintala
"""

import pytest
from fastapi.testclient import TestClient
from src.serving.app import app


@pytest.fixture
def client():
    return TestClient(app)


class TestServingAPI:

    def test_root(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data

    def test_health(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["model_loaded"] is True

    def test_predict_single(self, client):
        payload = {"ticker": "AAPL", "date": "2024-01-15"}
        response = client.post("/predict", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["ticker"] == "AAPL"
        assert data["signal"] in ["BUY", "SELL", "HOLD"]
        assert 0 <= data["confidence"] <= 1

    def test_predict_batch(self, client):
        payload = [
            {"ticker": "AAPL", "date": "2024-01-15"},
            {"ticker": "MSFT", "date": "2024-01-15"},
        ]
        response = client.post("/predict/batch", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 2

    def test_metrics_endpoint(self, client):
        response = client.get("/metrics")
        assert response.status_code == 200
