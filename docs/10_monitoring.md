# 10. Monitoring & Observability

## What Is It?

Monitoring tracks the health of both your infrastructure (DevOps) and your models (MLOps). Observability means you can debug problems from the outside by looking at metrics, logs, and traces.

## The Three Pillars

| Pillar | Tool | What It Captures |
|--------|------|-----------------|
| **Metrics** | Prometheus | Numeric measurements over time |
| **Logs** | structlog / ELK | Individual events with context |
| **Traces** | Jaeger | Request flow across services |

## ML-Specific Metrics

| Metric | Type | Alert Threshold |
|--------|------|----------------|
| prediction_latency_seconds | Histogram | p99 > 100ms |
| predictions_total | Counter | - |
| prediction_errors_total | Counter | > 1% error rate |
| data_drift_psi | Gauge | > 0.2 |
| model_accuracy | Gauge | < baseline - 5% |

## Grafana Dashboards

- **System**: Latency, throughput, error rates, CPU/memory
- **Model**: Accuracy trends, drift scores, feature importance changes
- **Business**: Daily P&L, Sharpe ratio, hit rate

### Code Reference

See [`src/monitoring/`](../src/monitoring/)

---
*Author: Ram Chandra Chintala*
