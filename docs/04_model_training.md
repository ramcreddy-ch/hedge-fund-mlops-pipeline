# 4. Model Training

## What Is It?

Model training is fitting an algorithm to data. In MLOps, the emphasis is on reproducibility, automation, and validation — not just accuracy.

## Critical: Time-Series Cross-Validation
>
> **Never use random splits for financial data.** Random splitting leaks future data into training, creating artificially high performance that collapses in production.

We use **walk-forward validation**:

```
Train: [Jan-Jun] → Test: [Jul]
Train: [Jan-Jul] → Test: [Aug]
Train: [Jan-Aug] → Test: [Sep]
```

## Model Choice: Gradient Boosting

| Criteria | Why GBM Wins |
|----------|-------------|
| Tabular data | Tree models dominate structured data |
| Interpretability | Feature importance is built-in |
| Speed | Training in seconds, inference in ms |
| Robustness | Handles missing values, outliers |

## Validation Against Baseline

Every new model must beat a baseline (currently: random coin flip at 50%). In production, the baseline would be the currently deployed model.

### Code Reference

See [`src/training/train.py`](../src/training/train.py)

---
*Author: Ram Chandra Chintala*
