"""Metric catalog, dimension weights and shared constants."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"
DIMENSIONS = ["Project", "Development", "Quality", "Resource", "Communication"]
RAG_ORDER = {"Green": 0, "Amber": 1, "Red": 2}
# RAG bands for health scores, dimensions and metrics: Green >= 90, Amber 70-90, Red < 70
GREEN_MIN, AMBER_MIN = 90, 70


def load_catalog() -> pd.DataFrame:
    return pd.read_csv(CONFIG / "metric_catalog.csv")


def load_dimension_weights() -> dict[str, float]:
    d = pd.read_csv(CONFIG / "dimension_weights.csv")
    return dict(zip(d.dimension, d.weight))


def metric_ids() -> list[str]:
    return load_catalog().metric_id.tolist()


def rag_from_score(score: float) -> str:
    if score is None or pd.isna(score):
        return "n/a"
    return "Green" if score >= GREEN_MIN else "Amber" if score >= AMBER_MIN else "Red"


# Metrics where a negative value is legitimate (under budget, ahead of schedule, scope removed)
SIGNED_METRICS = {"budget_variance_pct", "schedule_variance_days", "scope_change_pct"}
