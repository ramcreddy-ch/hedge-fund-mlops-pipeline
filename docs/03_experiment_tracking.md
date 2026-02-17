# 3. Experiment Tracking

## What Is It?

Experiment tracking records every model training run — parameters, metrics, code version, and artifacts — so you can reproduce any result and compare runs scientifically.

## Why It Matters

Without tracking, ML becomes "guess and check." In a hedge fund, you need audit trails for regulatory compliance and to prove that model selection was systematic, not arbitrary.

## Our Stack: MLflow

### What Gets Tracked

| Category | Examples |
|----------|---------|
| **Parameters** | learning_rate=0.05, n_estimators=200, max_depth=5 |
| **Metrics** | AUC=0.68, F1=0.61, Sharpe=1.82 |
| **Artifacts** | Trained model, feature importance CSV, confusion matrix |
| **Tags** | author, data_version, experiment_type |

### Key Commands

```bash
# Set tracking server
export MLFLOW_TRACKING_URI=http://localhost:5000

# View experiments
mlflow experiments search

# Compare runs
mlflow runs compare --run-ids run1,run2,run3
```

### Code Reference

See [`src/training/train.py`](../src/training/train.py)

---
*Author: Ram Chandra Chintala*
