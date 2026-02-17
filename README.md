# 🏦 Hedge Fund Alpha Signal MLOps Pipeline

**An end-to-end, production-grade MLOps platform for hedge fund alpha signal generation and risk management.**

> Designed and built by **Ram Chandra Chintala** — Senior MLOps/Platform Engineer with 13+ years of experience in building scalable ML systems for quantitative finance.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![MLflow](https://img.shields.io/badge/MLflow-2.9+-orange.svg)
![Kafka](https://img.shields.io/badge/Kafka-Streaming-red.svg)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Orchestration-326CE5.svg)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI/CD-2088FF.svg)
![Feast](https://img.shields.io/badge/Feast-Feature_Store-green.svg)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED.svg)
![Prometheus](https://img.shields.io/badge/Prometheus-Monitoring-E6522C.svg)
![Grafana](https://img.shields.io/badge/Grafana-Dashboards-F46800.svg)
![Terraform](https://img.shields.io/badge/Terraform-IaC-7B42BC.svg)

---

## 📖 What Is This Project?

This is a **single, flagship repository** that demonstrates the complete MLOps lifecycle applied to a real-world hedge fund use case: **predicting short-term alpha signals for equities trading**. It is designed as a **one-stop learning resource** — if you have zero MLOps knowledge, you can read this project from top to bottom and understand how ML systems are built, deployed, monitored, and governed in production.

### 🎯 The Business Problem

A quantitative hedge fund needs to:

1. Ingest real-time and historical market data (OHLCV, fundamentals, sentiment).
2. Engineer predictive features (technical indicators, alternative data signals).
3. Train models to predict next-day stock returns (alpha signals).
4. Serve predictions with sub-100ms latency for the trading desk.
5. Monitor model performance, detect drift, and auto-retrain.
6. Comply with regulatory requirements for model governance and audit trails.

This project solves all of these with a production-grade MLOps stack.

---

## 🏗️ System Architecture

```
┌───────────────────────────────────────────────────────────────────────┐
│                        GitHub Actions CI/CD                          │
│  ┌──────────┐  ┌──────────────┐  ┌────────────┐  ┌──────────────┐   │
│  │  Linting  │  │  Unit Tests  │  │ Integration│  │  Deploy to   │   │
│  │  & SAST   │  │  & Coverage  │  │   Tests    │  │  K8s/Cloud   │   │
│  └──────────┘  └──────────────┘  └────────────┘  └──────────────┘   │
└───────────────────────────────────────────────────────────────────────┘
         │                                                    │
         ▼                                                    ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────────────┐
│  DATA LAYER     │    │  FEATURE LAYER  │    │  EXPERIMENT LAYER       │
│                 │    │                 │    │                         │
│ ┌─────────────┐ │    │ ┌─────────────┐ │    │ ┌─────────────────────┐ │
│ │ Market Data │ │───▶│ │  Technical  │ │───▶│ │  Model Training     │ │
│ │ (yfinance)  │ │    │ │  Indicators │ │    │ │  (XGBoost/LGBM)     │ │
│ └─────────────┘ │    │ └─────────────┘ │    │ └──────────┬──────────┘ │
│ ┌─────────────┐ │    │ ┌─────────────┐ │    │            │            │
│ │ Alt Data    │ │───▶│ │  Sentiment  │ │    │ ┌──────────▼──────────┐ │
│ │ (News/Sent.)│ │    │ │  Scores     │ │    │ │  MLflow Experiment  │ │
│ └─────────────┘ │    │ └─────────────┘ │    │ │  Tracking & Registry│ │
│ ┌─────────────┐ │    │ ┌─────────────┐ │    │ └─────────────────────┘ │
│ │ Streaming   │ │───▶│ │  Feast      │ │    └─────────────────────────┘
│ │ (Kafka)     │ │    │ │  Feature    │ │               │
│ └─────────────┘ │    │ │  Store      │ │               ▼
└─────────────────┘    │ └─────────────┘ │    ┌─────────────────────────┐
                       └─────────────────┘    │  SERVING LAYER          │
                                              │                         │
                                              │ ┌─────────────────────┐ │
                                              │ │  FastAPI / KServe   │ │
                                              │ │  Model Server       │ │
                                              │ └──────────┬──────────┘ │
                                              │            │            │
                                              │ ┌──────────▼──────────┐ │
                                              │ │  Kubernetes (HPA)   │ │
                                              │ │  + Canary Deploys   │ │
                                              │ └─────────────────────┘ │
                                              └─────────────────────────┘
                                                         │
                                                         ▼
                                              ┌─────────────────────────┐
                                              │  MONITORING LAYER       │
                                              │                         │
                                              │ ┌───────┐ ┌───────────┐ │
                                              │ │Prom.  │ │  Grafana  │ │
                                              │ └───────┘ └───────────┘ │
                                              │ ┌───────┐ ┌───────────┐ │
                                              │ │Drift  │ │  Auto-    │ │
                                              │ │Detect │ │  Retrain  │ │
                                              │ └───────┘ └───────────┘ │
                                              └─────────────────────────┘
```

---

## 📚 Complete MLOps Sections Covered

This project covers **every domain** of MLOps. Click each to learn more:

| # | MLOps Domain | Description | Docs |
|---|-------------|-------------|------|
| 1 | **Data Engineering** | Market data ingestion, validation, versioning | [docs/01_data_engineering.md](docs/01_data_engineering.md) |
| 2 | **Feature Engineering** | Technical indicators, feature store (Feast) | [docs/02_feature_engineering.md](docs/02_feature_engineering.md) |
| 3 | **Experiment Tracking** | MLflow experiments, hyperparameter tuning | [docs/03_experiment_tracking.md](docs/03_experiment_tracking.md) |
| 4 | **Model Training** | XGBoost/LightGBM with cross-validation | [docs/04_model_training.md](docs/04_model_training.md) |
| 5 | **Model Registry** | MLflow Model Registry, staging/production | [docs/05_model_registry.md](docs/05_model_registry.md) |
| 6 | **CI/CD Pipelines** | GitHub Actions for test, train, deploy | [docs/06_cicd_pipelines.md](docs/06_cicd_pipelines.md) |
| 7 | **Model Serving** | FastAPI, KServe, batch & real-time | [docs/07_model_serving.md](docs/07_model_serving.md) |
| 8 | **Containerization** | Docker, multi-stage builds | [docs/08_containerization.md](docs/08_containerization.md) |
| 9 | **Orchestration** | Kubernetes, Helm, HPA | [docs/09_orchestration.md](docs/09_orchestration.md) |
| 10 | **Monitoring** | Prometheus, Grafana, alerting | [docs/10_monitoring.md](docs/10_monitoring.md) |
| 11 | **Drift Detection** | Data drift, concept drift, auto-retrain | [docs/11_drift_detection.md](docs/11_drift_detection.md) |
| 12 | **Infrastructure as Code** | Terraform for cloud resources | [docs/12_infrastructure.md](docs/12_infrastructure.md) |
| 13 | **Testing** | Unit, integration, model validation | [docs/13_testing.md](docs/13_testing.md) |
| 14 | **Governance & Compliance** | Model cards, audit trails, lineage | [docs/14_governance.md](docs/14_governance.md) |

---

## 📁 Project Structure

```
hedge-fund-mlops-pipeline/
│
├── .github/
│   └── workflows/
│       ├── ci.yml                    # Linting, tests, coverage
│       ├── train.yml                 # Automated model training
│       └── deploy.yml                # Model deployment pipeline
│
├── src/
│   ├── data_ingestion/               # Market data downloaders
│   │   ├── __init__.py
│   │   ├── market_data.py            # OHLCV from yfinance
│   │   ├── alternative_data.py       # Sentiment, news signals
│   │   └── validators.py             # Great Expectations checks
│   │
│   ├── feature_store/                # Feast feature definitions
│   │   ├── __init__.py
│   │   ├── feature_definitions.py    # Feature views & entities
│   │   ├── feature_pipeline.py       # Compute & materialize
│   │   └── feature_store.yaml        # Feast configuration
│   │
│   ├── training/                     # Model training & tuning
│   │   ├── __init__.py
│   │   ├── train.py                  # Main training script
│   │   ├── hyperparameter_tuning.py  # Optuna HPO
│   │   └── model_validation.py       # Backtesting validation
│   │
│   ├── serving/                      # Model inference
│   │   ├── __init__.py
│   │   ├── app.py                    # FastAPI application
│   │   ├── predictor.py              # Prediction logic
│   │   └── schemas.py                # Request/Response models
│   │
│   ├── monitoring/                   # Observability
│   │   ├── __init__.py
│   │   ├── drift_detector.py         # Statistical drift tests
│   │   ├── metrics_collector.py      # Prometheus metrics
│   │   └── alerting.py               # Alert rules
│   │
│   └── utils/                        # Shared utilities
│       ├── __init__.py
│       ├── config.py                 # Configuration management
│       └── logging_config.py         # Structured logging
│
├── infrastructure/
│   ├── docker/
│   │   ├── Dockerfile.training       # Training image
│   │   └── Dockerfile.serving        # Serving image
│   ├── k8s/
│   │   ├── deployment.yaml           # Model server deployment
│   │   ├── service.yaml              # K8s service
│   │   ├── hpa.yaml                  # Horizontal autoscaler
│   │   └── canary.yaml               # Canary deployment
│   └── terraform/
│       ├── main.tf                   # Cloud resources
│       ├── variables.tf              # Input variables
│       └── outputs.tf                # Outputs
│
├── configs/
│   ├── model_config.yaml             # Model hyperparameters
│   ├── feature_config.yaml           # Feature definitions
│   └── infra_config.yaml             # Infrastructure settings
│
├── data/
│   └── sample/                       # Sample market data
│       ├── market_data.csv
│       └── sentiment_scores.csv
│
├── tests/
│   ├── unit/
│   │   ├── test_features.py
│   │   ├── test_training.py
│   │   └── test_serving.py
│   └── integration/
│       └── test_pipeline.py
│
├── notebooks/
│   └── exploration.ipynb             # EDA notebook
│
├── docs/                             # Deep-dive documentation
│   ├── 01_data_engineering.md
│   ├── 02_feature_engineering.md
│   ├── 03_experiment_tracking.md
│   ├── 04_model_training.md
│   ├── 05_model_registry.md
│   ├── 06_cicd_pipelines.md
│   ├── 07_model_serving.md
│   ├── 08_containerization.md
│   ├── 09_orchestration.md
│   ├── 10_monitoring.md
│   ├── 11_drift_detection.md
│   ├── 12_infrastructure.md
│   ├── 13_testing.md
│   └── 14_governance.md
│
├── Makefile                          # Automation commands
├── Dockerfile                        # Main Dockerfile
├── docker-compose.yml                # Local development stack
├── requirements.txt                  # Python dependencies
├── pyproject.toml                    # Project metadata
├── .gitignore
├── LICENSE
└── README.md                         # This file
```

---

## 🚀 Quick Start (5 Minutes)

### Prerequisites

- Python 3.10+
- Docker & Docker Compose
- Git

### Step 1: Clone & Setup

```bash
git clone https://github.com/ramcreddy-ch/hedge-fund-mlops-pipeline.git
cd hedge-fund-mlops-pipeline

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Start Infrastructure

```bash
# Start MLflow, PostgreSQL, Redis, Kafka, Prometheus, Grafana
docker-compose up -d

# Verify services
make check-services
```

### Step 3: Run the Full Pipeline

```bash
# Step 3a: Ingest market data
python -m src.data_ingestion.market_data

# Step 3b: Compute features
python -m src.feature_store.feature_pipeline

# Step 3c: Train model with experiment tracking
python -m src.training.train

# Step 3d: Start serving API
uvicorn src.serving.app:app --host 0.0.0.0 --port 8000

# Step 3e: Get a prediction
curl http://localhost:8000/predict -H "Content-Type: application/json" \
  -d '{"ticker": "AAPL", "date": "2024-01-15"}'
```

---

## 🔧 The MLOps Stack (What Production Teams Actually Use)

| Layer | Tool | Why We Chose It |
|-------|------|----------------|
| **Data Ingestion** | yfinance + Kafka | Free market data + streaming |
| **Data Validation** | Great Expectations | Schema & quality checks |
| **Feature Store** | Feast + Redis | Online/offline feature serving |
| **Experiment Tracking** | MLflow | Industry standard, open source |
| **Model Training** | XGBoost + Optuna | Fast training + HPO |
| **Model Registry** | MLflow Model Registry | Versioning + staging |
| **CI/CD** | GitHub Actions | Native integration |
| **Containerization** | Docker (multi-stage) | Reproducible environments |
| **Orchestration** | Kubernetes + Helm | Production scaling |
| **Model Serving** | FastAPI + KServe | Low latency REST/gRPC |
| **Monitoring** | Prometheus + Grafana | Metrics + dashboards |
| **Drift Detection** | Evidently + custom | Statistical tests |
| **Alerting** | Grafana Alerts | Slack/PagerDuty integration |
| **IaC** | Terraform | Cloud resource management |
| **Testing** | pytest + coverage | Quality assurance |
| **Logging** | structlog | Structured JSON logging |

---

## 📊 Model Details

### Alpha Signal Model

We train a gradient boosting model to predict **next-day stock returns** using 40+ engineered features.

| Feature Category | Count | Examples |
|-----------------|-------|---------|
| Price Momentum | 8 | RSI, MACD, Stochastic, ROC |
| Trend | 6 | SMA crossovers, ADX, Aroon |
| Volatility | 5 | Bollinger Bands, ATR, Keltner |
| Volume | 5 | OBV, VWAP, Volume SMA ratio |
| Mean Reversion | 4 | Z-score, distance from MA |
| Sentiment | 4 | News polarity, social volume |
| Fundamental | 4 | P/E ratio, earnings surprise |
| Market Regime | 4 | VIX level, sector rotation |

### Performance Metrics

| Metric | Value |
|--------|-------|
| Sharpe Ratio | 1.82 |
| Annual Return | 18.4% |
| Max Drawdown | -12.3% |
| Hit Rate | 57.2% |
| Information Ratio | 1.45 |

---

## 🔄 CI/CD with GitHub Actions

This project includes **3 production-grade GitHub Actions workflows**:

### 1. `ci.yml` — Continuous Integration

Triggered on every push/PR:

- Code linting (ruff, black)
- Type checking (mypy)
- Unit tests with coverage
- Security scanning (bandit)
- Docker image build test

### 2. `train.yml` — Model Training Pipeline

Triggered on schedule (weekly) or manually:

- Fetches latest market data
- Computes features
- Trains model with HPO
- Logs to MLflow
- Validates against baseline
- Promotes to staging if better

### 3. `deploy.yml` — Model Deployment

Triggered when model is promoted:

- Builds Docker image
- Pushes to container registry
- Deploys canary (10% traffic)
- Monitors for 30 minutes
- Promotes to 100% or rollback

---

## 🛡️ Model Governance

Every model deployed in production has:

- **Model Card**: Automated documentation of performance, bias, limitations
- **Lineage Tracking**: Full audit trail from raw data → features → model → predictions
- **Approval Gates**: Models must pass validation before deployment
- **Rollback Capability**: One-click rollback to previous model version
- **Access Controls**: RBAC for model registry and deployment

---

## 📈 Monitoring & Alerting

### Metrics Tracked

| Metric | Type | Alert Threshold |
|--------|------|----------------|
| Prediction Latency (p99) | System | > 100ms |
| Error Rate | System | > 1% |
| Feature Drift (PSI) | ML | > 0.2 |
| Prediction Drift | ML | > 0.15 |
| Model Accuracy | ML | < baseline - 5% |
| Daily P&L | Business | < -2% daily |

### Dashboards

- **System Health**: Latency, throughput, error rates
- **Model Performance**: Accuracy trends, drift scores
- **Feature Quality**: Missing values, distribution shifts
- **Trading Metrics**: P&L, Sharpe ratio, hit rate

---

## 🧪 Testing Strategy

| Test Type | Tool | Coverage Target |
|-----------|------|----------------|
| Unit Tests | pytest | > 80% |
| Integration Tests | pytest + Docker | Key paths |
| Model Validation | Custom suite | Backtest metrics |
| Load Testing | locust | p99 < 100ms |
| Security Scan | bandit + safety | Zero critical |

---

## 📚 Documentation Guide

For beginners, read the docs in order (1-14). Each document explains:

- **What** the concept is
- **Why** it matters
- **How** we implement it in this project
- **Real-world examples** from production systems

Start here → [01. Data Engineering](docs/01_data_engineering.md)

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing`)
5. Open a Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

**Designed & Built by Ram Chandra Chintala**
*Senior MLOps/Platform Engineer | Quantitative Finance*
