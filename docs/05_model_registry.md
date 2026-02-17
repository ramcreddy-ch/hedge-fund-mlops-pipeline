# 5. Model Registry

## What Is It?

A model registry is a centralized store for managing model versions, stages, and metadata. It acts as the "source of truth" for which model is in production.

## MLflow Model Registry Stages

| Stage | Purpose |
|-------|---------|
| **None** | Just trained, not yet evaluated |
| **Staging** | Passed validation, awaiting production approval |
| **Production** | Currently serving live traffic |
| **Archived** | Retired from production |

## Workflow

1. Train model → auto-registered as "None"
2. Validation passes → promoted to "Staging"
3. A/B test or shadow deploy → promoted to "Production"
4. New model takes over → old one moved to "Archived"

## Key Commands

```bash
# List all model versions
mlflow models list -n alpha_signal_model

# Transition stage
mlflow models transition-stage -n alpha_signal_model -v 3 -s Production
```

---
*Author: Ram Chandra Chintala*
