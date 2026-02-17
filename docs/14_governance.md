# 14. Model Governance & Compliance

## What Is It?

Model governance ensures that ML models are transparent, auditable, fair, and compliant with regulatory requirements. In financial services, this is not optional — regulators like the SEC and FCA require it.

## The Four Pillars of ML Governance

### 1. Model Cards

Every model must have a "nutrition label" that describes:

- Purpose and intended use
- Training data and methodology
- Performance metrics and limitations
- Known biases and failure modes

### 2. Lineage Tracking

Full audit trail from raw data → features → model → predictions:

```
Data Version (DVC hash) → Feature Version (Feast) → Model Version (MLflow) → Prediction ID
```

### 3. Approval Gates

| Gate | Check | Approver |
|------|-------|----------|
| Data Quality | Schema validation | Automated |
| Model Performance | Beat baseline by 2% | Data Science Lead |
| Bias Check | Fairness metrics | Compliance |
| Code Review | PR approval | Engineering Lead |

### 4. Rollback Capability

- Every model version is stored in MLflow Model Registry
- One-click rollback to any previous version
- Automatic rollback if canary deployment fails

## Regulatory Context (Financial Services)

- **SR 11-7**: Federal Reserve guidance on model risk management
- **MiFID II**: Requires transparency in algorithmic trading
- **GDPR**: Right to explanation for automated decisions

---
*Author: Ram Chandra Chintala*
