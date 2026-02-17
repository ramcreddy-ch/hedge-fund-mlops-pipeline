"""
Drift Detection & Auto-Retraining Module

Monitors production model for data drift, concept drift, and performance
degradation. Automatically triggers retraining when drift exceeds thresholds.

Author: Ram Chandra Chintala
"""

import pandas as pd
import numpy as np
from scipy import stats
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional
import logging
import json

logger = logging.getLogger(__name__)


@dataclass
class DriftReport:
    """Report from drift detection analysis."""
    timestamp: str
    features_analyzed: int
    features_drifted: int
    drift_detected: bool
    details: list = field(default_factory=list)
    action: str = "none"  # none, alert, retrain


class ProductionMonitor:
    """
    Monitors deployed ML models for drift and degradation.

    Implements three types of monitoring:
    1. Data Drift: Statistical tests on input feature distributions
    2. Concept Drift: Performance metric degradation over time
    3. Prediction Drift: Change in model output distributions

    In production, this runs as a scheduled job (hourly/daily) and
    integrates with Prometheus for metric exposure and Slack for alerts.
    """

    def __init__(
        self,
        significance_level: float = 0.05,
        psi_threshold: float = 0.2,
        performance_degradation_threshold: float = 0.05,
    ):
        self.significance_level = significance_level
        self.psi_threshold = psi_threshold
        self.perf_threshold = performance_degradation_threshold
        self.baseline_stats = {}

    def set_baseline(self, reference_data: pd.DataFrame, feature_cols: list[str]):
        """
        Set baseline distributions from training/reference data.

        This should be called once when the model is deployed, using
        the same data the model was trained on.
        """
        self.baseline_stats = {}
        for col in feature_cols:
            self.baseline_stats[col] = {
                "mean": reference_data[col].mean(),
                "std": reference_data[col].std(),
                "min": reference_data[col].min(),
                "max": reference_data[col].max(),
                "distribution": reference_data[col].values,
            }
        logger.info(f"Baseline set for {len(feature_cols)} features")

    def check_data_drift(
        self,
        production_data: pd.DataFrame,
        feature_cols: list[str],
    ) -> DriftReport:
        """
        Check for data drift using KS test and PSI.

        The Kolmogorov-Smirnov test checks if two samples come from
        the same distribution. PSI measures population stability.

        Args:
            production_data: Recent production data
            feature_cols: Features to check

        Returns:
            DriftReport with per-feature results
        """
        details = []
        drifted_count = 0

        for col in feature_cols:
            if col not in self.baseline_stats:
                continue

            ref_values = self.baseline_stats[col]["distribution"]
            prod_values = production_data[col].values

            # KS Test
            ks_stat, ks_pvalue = stats.ks_2samp(ref_values, prod_values)
            is_drifted = ks_pvalue < self.significance_level

            # PSI
            psi = self._calculate_psi(ref_values, prod_values)

            if is_drifted or psi > self.psi_threshold:
                drifted_count += 1

            details.append({
                "feature": col,
                "ks_statistic": round(ks_stat, 4),
                "ks_pvalue": round(ks_pvalue, 4),
                "psi": round(psi, 4),
                "drifted": is_drifted or psi > self.psi_threshold,
            })

        # Determine action
        drift_ratio = drifted_count / max(len(feature_cols), 1)
        if drift_ratio > 0.3:
            action = "retrain"
        elif drift_ratio > 0.1:
            action = "alert"
        else:
            action = "none"

        report = DriftReport(
            timestamp=datetime.now().isoformat(),
            features_analyzed=len(feature_cols),
            features_drifted=drifted_count,
            drift_detected=drifted_count > 0,
            details=details,
            action=action,
        )

        logger.info(
            f"Drift check: {drifted_count}/{len(feature_cols)} features drifted. "
            f"Action: {action}"
        )

        return report

    def _calculate_psi(
        self,
        reference: np.ndarray,
        current: np.ndarray,
        n_bins: int = 10
    ) -> float:
        """
        Calculate Population Stability Index.

        PSI < 0.1  → No significant change
        0.1-0.2    → Moderate change (investigate)
        > 0.2      → Significant change (action required)
        """
        breakpoints = np.percentile(reference, np.linspace(0, 100, n_bins + 1))
        breakpoints = np.unique(breakpoints)

        ref_counts = np.histogram(reference, bins=breakpoints)[0]
        cur_counts = np.histogram(current, bins=breakpoints)[0]

        ref_pct = np.clip(ref_counts / len(reference), 0.0001, None)
        cur_pct = np.clip(cur_counts / len(current), 0.0001, None)

        psi = np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct))
        return psi

    def check_performance_drift(
        self,
        current_accuracy: float,
        baseline_accuracy: float,
    ) -> dict:
        """Check if model performance has degraded beyond threshold."""
        degradation = baseline_accuracy - current_accuracy
        is_degraded = degradation > self.perf_threshold

        result = {
            "baseline_accuracy": baseline_accuracy,
            "current_accuracy": current_accuracy,
            "degradation": degradation,
            "is_degraded": is_degraded,
            "action": "retrain" if is_degraded else "none",
        }

        if is_degraded:
            logger.warning(f"Performance degraded by {degradation:.2%}")

        return result

    def print_report(self, report: DriftReport):
        """Print formatted drift report."""
        print("\n" + "=" * 60)
        print("DRIFT DETECTION REPORT")
        print("=" * 60)
        print(f"Timestamp:         {report.timestamp}")
        print(f"Features Analyzed: {report.features_analyzed}")
        print(f"Features Drifted:  {report.features_drifted}")
        print(f"Drift Detected:    {report.drift_detected}")
        print(f"Recommended Action:{report.action.upper()}")
        print("-" * 60)
        for d in report.details:
            status = "⚠️ DRIFT" if d["drifted"] else "✓ OK"
            print(f"  {d['feature']:30s} KS={d['ks_statistic']:.3f} "
                  f"PSI={d['psi']:.3f} {status}")
        print("=" * 60)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # Demo
    np.random.seed(42)
    ref = pd.DataFrame({
        "feature_1": np.random.normal(0, 1, 1000),
        "feature_2": np.random.normal(5, 2, 1000),
        "feature_3": np.random.exponential(1, 1000),
    })

    # Simulate drift in feature_1 and feature_3
    prod = pd.DataFrame({
        "feature_1": np.random.normal(0.5, 1.3, 500),  # shifted
        "feature_2": np.random.normal(5, 2, 500),       # no drift
        "feature_3": np.random.exponential(2, 500),      # shifted
    })

    monitor = ProductionMonitor()
    monitor.set_baseline(ref, ["feature_1", "feature_2", "feature_3"])
    report = monitor.check_data_drift(prod, ["feature_1", "feature_2", "feature_3"])
    monitor.print_report(report)
