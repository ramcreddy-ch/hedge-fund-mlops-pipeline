# 11. Drift Detection & Auto-Retraining

## What Is It?

Drift detection identifies when the statistical properties of production data diverge from training data. Auto-retraining automatically triggers a new training run when drift exceeds thresholds.

## Types of Drift

| Type | Definition | Detection Method |
|------|-----------|-----------------|
| **Data Drift** | Input features change distribution | KS Test, PSI |
| **Concept Drift** | Relationship between features and target changes | Performance monitoring |
| **Prediction Drift** | Model output distribution shifts | Output distribution analysis |

## Our Detection Methods

### 1. Kolmogorov-Smirnov (KS) Test

Compares two distributions statistically. If p-value < 0.05, the distributions are significantly different.

### 2. Population Stability Index (PSI)

| PSI Value | Interpretation |
|-----------|---------------|
| < 0.1 | No significant change |
| 0.1 - 0.2 | Moderate change (investigate) |
| > 0.2 | Significant change (retrain!) |

## Auto-Retraining Pipeline

```
Drift Detected → Fetch Fresh Data → Retrain Model → Validate → Deploy (if better)
```

### Code Reference

See [`src/monitoring/drift_detector.py`](../src/monitoring/drift_detector.py)

---
*Author: Ram Chandra Chintala*
