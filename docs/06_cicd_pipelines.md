# 6. CI/CD Pipelines

## What Is It?

CI/CD (Continuous Integration / Continuous Deployment) automates code testing, model training, and deployment. In MLOps, CI/CD extends beyond code to include data validation and model validation.

## Our 3 GitHub Actions Pipelines

### Pipeline 1: `ci.yml` — Every Push

| Stage | Tools | Purpose |
|-------|-------|---------|
| Lint | ruff, black | Code formatting |
| Type Check | mypy | Static analysis |
| Security | bandit, safety | Vulnerability scan |
| Unit Tests | pytest | Feature & API tests |
| Docker Build | docker | Image verification |

### Pipeline 2: `train.yml` — Weekly + On Demand

Automates the full training pipeline: data ingestion → feature engineering → model training → validation → registration.

### Pipeline 3: `deploy.yml` — Manual Trigger

Builds Docker image, pushes to container registry, and deploys with canary rollout strategy.

## MLOps-Specific CI/CD

Unlike regular software CI/CD, ML pipelines also validate:

- **Data quality**: Is the new training data valid?
- **Model performance**: Does the new model beat the baseline?
- **Feature drift**: Have input distributions shifted?

### Code Reference

See [`.github/workflows/`](../.github/workflows/)

---
*Author: Ram Chandra Chintala*
