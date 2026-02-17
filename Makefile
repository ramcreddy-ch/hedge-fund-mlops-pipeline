# ──────────────────────────────────────────────────
# Makefile — Hedge Fund Alpha Signal MLOps
# Automation for the complete ML lifecycle
#
# Author: Ram Chandra Chintala
# ──────────────────────────────────────────────────

.PHONY: help setup infra-up infra-down ingest features train serve test lint clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ─── Setup ─────────────────────────────────────
setup: ## Install dependencies
	pip install -r requirements.txt
	@echo "✓ Dependencies installed"

# ─── Infrastructure ───────────────────────────
infra-up: ## Start local infrastructure
	docker-compose up -d
	@echo "✓ Infrastructure started"
	@echo "  MLflow:     http://localhost:5000"
	@echo "  Grafana:    http://localhost:3000"
	@echo "  Prometheus: http://localhost:9090"

infra-down: ## Stop local infrastructure
	docker-compose down
	@echo "✓ Infrastructure stopped"

check-services: ## Verify all services are healthy
	@echo "Checking services..."
	@curl -sf http://localhost:5000/health > /dev/null && echo "  ✓ MLflow" || echo "  ✗ MLflow"
	@curl -sf http://localhost:3000/api/health > /dev/null && echo "  ✓ Grafana" || echo "  ✗ Grafana"
	@curl -sf http://localhost:9090/-/healthy > /dev/null && echo "  ✓ Prometheus" || echo "  ✗ Prometheus"

# ─── ML Pipeline ──────────────────────────────
ingest: ## Fetch market data
	python -m src.data_ingestion.market_data
	@echo "✓ Data ingestion complete"

features: ## Compute features
	python -m src.feature_store.feature_pipeline
	@echo "✓ Feature engineering complete"

train: ## Train the alpha signal model
	python -m src.training.train
	@echo "✓ Model training complete"

serve: ## Start serving API
	uvicorn src.serving.app:app --host 0.0.0.0 --port 8000 --reload
	@echo "✓ Serving API started at http://localhost:8000"

pipeline: ingest features train ## Run full pipeline (ingest → features → train)
	@echo "✓ Full pipeline complete"

# ─── Monitoring ───────────────────────────────
drift-check: ## Run drift detection
	python -m src.monitoring.drift_detector
	@echo "✓ Drift check complete"

# ─── Testing ──────────────────────────────────
test: ## Run unit tests
	pytest tests/ -v --cov=src --cov-report=term-missing
	@echo "✓ All tests passed"

# ─── Code Quality ─────────────────────────────
lint: ## Run linting
	ruff check src/ tests/
	black --check src/ tests/
	@echo "✓ Lint checks passed"

format: ## Auto-format code
	black src/ tests/
	ruff check --fix src/ tests/
	@echo "✓ Code formatted"

# ─── Cleanup ──────────────────────────────────
clean: ## Remove generated files
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache
	rm -rf mlruns/ *.csv *.json
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@echo "✓ Cleaned up"
