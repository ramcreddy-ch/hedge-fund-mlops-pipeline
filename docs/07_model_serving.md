# 7. Model Serving

## What Is It?

Model serving is the process of making ML predictions available to downstream systems via APIs or message queues.

## Serving Modes

| Mode | Latency | Use Case |
|------|---------|----------|
| **Real-Time** (REST) | < 100ms | Trading decisions, fraud alerts |
| **Batch** (Offline) | Minutes | End-of-day risk reports |
| **Streaming** (Kafka) | < 1s | Continuous signal generation |

## Our Implementation: FastAPI + Prometheus

### Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/predict` | POST | Single prediction |
| `/predict/batch` | POST | Batch predictions |
| `/health` | GET | Liveness/readiness |
| `/metrics` | GET | Prometheus metrics |

### Production Serving Architecture

```
                    ┌─ Pod 1 (FastAPI)
Load Balancer ──────┼─ Pod 2 (FastAPI)
                    ├─ Pod 3 (FastAPI)
                    └─ Pod Canary (new model)
```

### Code Reference

See [`src/serving/app.py`](../src/serving/app.py)

---
*Author: Ram Chandra Chintala*
