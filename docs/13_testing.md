# 13. Testing Strategy

## What Is It?

A comprehensive testing strategy ensures that ML systems are reliable, correct, and performant before they reach production.

## The Testing Pyramid for ML

```
         ┌─────────────┐
         │   E2E Tests  │  ← Full pipeline integration
         ├─────────────┤
         │  Integration │  ← API + model together
         ├─────────────┤
         │  Unit Tests  │  ← Individual functions
         └─────────────┘
```

## Test Types

| Type | What We Test | Tool |
|------|-------------|------|
| **Unit** | Feature functions, data validators | pytest |
| **Integration** | API endpoints, model loading | pytest + TestClient |
| **Model Validation** | Performance vs baseline | Custom suite |
| **Load** | Latency under traffic | locust |
| **Security** | Vulnerability scanning | bandit, safety |
| **Data** | Schema, quality, distribution | Great Expectations |

## Unit Test Examples

```python
def test_rsi_range(sample_data):
    """RSI must always be between 0 and 100."""
    result = engineer.compute_all_features(sample_data)
    assert result["rsi_14"].dropna().between(0, 100).all()
```

### Code Reference

See [`tests/`](../tests/)

---
*Author: Ram Chandra Chintala*
