"""Metric catalog, dimension weights and shared constants."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"
DIMENSIONS = ["Project", "Development", "Quality", "Resource", "Communication"]
RAG_ORDER = {"Green": 0, "Amber": 1, "Red": 2}
# Health-score RAG bands (overall and per dimension)
GREEN_MIN, AMBER_MIN = 75, 55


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
