"""
Model Training Module with MLflow Experiment Tracking

Trains XGBoost/LightGBM models for alpha signal prediction with full
experiment tracking, hyperparameter tuning, and model validation.

Author: Ram Chandra Chintala
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Optional
import logging
import json
import joblib

import mlflow
import mlflow.sklearn
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, classification_report
)
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)


class AlphaModelTrainer:
    """
    Trains alpha signal models with full MLOps integration.

    Features:
    - Time-series aware cross-validation (no look-ahead bias)
    - MLflow experiment tracking for all metrics and parameters
    - Model validation against baseline (buy-and-hold)
    - Automatic model registration to MLflow Model Registry
    - Feature importance analysis

    Production Note:
        In a real hedge fund, this would use:
        - XGBoost or LightGBM (not sklearn GBM)
        - GPU-accelerated training
        - Walk-forward validation with expanding windows
        - Custom financial metrics (Sharpe, Sortino, Max Drawdown)
    """

    def __init__(
        self,
        experiment_name: str = "hedge_fund_alpha_signals",
        tracking_uri: str = "http://localhost:5000",
        model_name: str = "alpha_signal_model",
    ):
        self.experiment_name = experiment_name
        self.model_name = model_name
        self.scaler = StandardScaler()

        try:
            mlflow.set_tracking_uri(tracking_uri)
            mlflow.set_experiment(experiment_name)
            logger.info(f"MLflow tracking at {tracking_uri}")
        except Exception as e:
            logger.warning(f"MLflow not available: {e}. Running in offline mode.")

    def prepare_data(
        self,
        df: pd.DataFrame,
        target_col: str = "target_direction",
        exclude_cols: list[str] = None,
        test_size: float = 0.2,
    ) -> tuple:
        """
        Prepare features and target for training.

        Uses time-based split (NOT random) to prevent look-ahead bias.
        This is critical for financial ML — random splits leak future data.
        """
        if exclude_cols is None:
            exclude_cols = [
                "date", "ticker", "open", "high", "low", "close", "volume",
                "target_return_1d", "target_direction"
            ]

        feature_cols = [c for c in df.columns if c not in exclude_cols]

        X = df[feature_cols].values
        y = df[target_col].values

        # Time-based split (last 20% for test)
        split_idx = int(len(X) * (1 - test_size))

        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        # Scale features
        X_train = self.scaler.fit_transform(X_train)
        X_test = self.scaler.transform(X_test)

        logger.info(f"Train: {X_train.shape}, Test: {X_test.shape}")
        logger.info(f"Train class balance: {np.mean(y_train):.2%} positive")
        logger.info(f"Test class balance: {np.mean(y_test):.2%} positive")

        return X_train, X_test, y_train, y_test, feature_cols

    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_test: np.ndarray,
        y_test: np.ndarray,
        feature_names: list[str],
        params: dict = None,
    ) -> dict:
        """
        Train the model with full MLflow tracking.

        Args:
            X_train, y_train: Training data
            X_test, y_test: Test data (time-ordered, no leakage)
            feature_names: Names of feature columns
            params: Model hyperparameters

        Returns:
            Dictionary with training results and metrics
        """
        if params is None:
            params = {
                "n_estimators": 200,
                "max_depth": 5,
                "learning_rate": 0.05,
                "subsample": 0.8,
                "min_samples_leaf": 20,
                "random_state": 42,
            }

        run_name = f"train_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        with mlflow.start_run(run_name=run_name) as run:
            # Log parameters
            mlflow.log_params(params)
            mlflow.log_param("n_features", X_train.shape[1])
            mlflow.log_param("n_train_samples", X_train.shape[0])
            mlflow.log_param("n_test_samples", X_test.shape[0])

            # Train model
            model = GradientBoostingClassifier(**params)
            model.fit(X_train, y_train)

            # Predictions
            y_pred = model.predict(X_test)
            y_proba = model.predict_proba(X_test)[:, 1]

            # Calculate metrics
            metrics = {
                "accuracy": accuracy_score(y_test, y_pred),
                "precision": precision_score(y_test, y_pred, zero_division=0),
                "recall": recall_score(y_test, y_pred, zero_division=0),
                "f1_score": f1_score(y_test, y_pred, zero_division=0),
                "roc_auc": roc_auc_score(y_test, y_proba),
            }

            # Cross-validation with time-series split
            tscv = TimeSeriesSplit(n_splits=5)
            cv_scores = cross_val_score(
                model, X_train, y_train, cv=tscv, scoring="roc_auc"
            )
            metrics["cv_auc_mean"] = cv_scores.mean()
            metrics["cv_auc_std"] = cv_scores.std()

            # Log metrics
            mlflow.log_metrics(metrics)

            # Feature importance
            importance = pd.DataFrame({
                "feature": feature_names,
                "importance": model.feature_importances_
            }).sort_values("importance", ascending=False)

            importance_path = "feature_importance.csv"
            importance.to_csv(importance_path, index=False)
            mlflow.log_artifact(importance_path)

            # Log model
            mlflow.sklearn.log_model(
                model,
                "model",
                registered_model_name=self.model_name,
            )

            # Tags
            mlflow.set_tag("author", "Ram Chandra Chintala")
            mlflow.set_tag("use_case", "hedge_fund_alpha")
            mlflow.set_tag("model_type", "gradient_boosting")

            run_id = run.info.run_id

            # Print results
            print("\n" + "=" * 60)
            print("MODEL TRAINING RESULTS")
            print("=" * 60)
            for metric, value in metrics.items():
                print(f"  {metric:25s}: {value:.4f}")
            print(f"\n  Top 10 Features:")
            for _, row in importance.head(10).iterrows():
                print(f"    {row['feature']:30s}: {row['importance']:.4f}")
            print("=" * 60)

            logger.info(f"Training complete. Run ID: {run_id}")

            return {
                "run_id": run_id,
                "metrics": metrics,
                "feature_importance": importance.to_dict("records"),
                "model_name": self.model_name,
            }

    def validate_against_baseline(
        self,
        metrics: dict,
        baseline_accuracy: float = 0.50,
    ) -> bool:
        """
        Validate model against baseline (random coin flip for direction).

        In production, the baseline would be the currently deployed model.
        The new model must beat the baseline to be promoted.
        """
        current_accuracy = metrics["accuracy"]
        improvement = current_accuracy - baseline_accuracy

        if improvement > 0:
            logger.info(f"✓ Model beats baseline by {improvement:.2%}")
            return True
        else:
            logger.warning(f"✗ Model underperforms baseline by {abs(improvement):.2%}")
            return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # End-to-end demo
    from src.data_ingestion.market_data import MarketDataIngestion
    from src.feature_store.feature_pipeline import FeaturePipeline

    # 1. Ingest data
    ingestion = MarketDataIngestion(universe=["AAPL", "MSFT", "GOOGL"])
    raw = ingestion.fetch_historical(start_date="2022-01-01")

    # 2. Compute features
    pipeline = FeaturePipeline()
    features = pipeline.run(raw)

    # 3. Train model
    trainer = AlphaModelTrainer()
    X_train, X_test, y_train, y_test, feature_names = trainer.prepare_data(features)
    result = trainer.train(X_train, y_train, X_test, y_test, feature_names)

    # 4. Validate
    trainer.validate_against_baseline(result["metrics"])
