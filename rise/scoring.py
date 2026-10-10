"""Metric scoring (0-100), dimension health and overall health score."""
from __future__ import annotations
import numpy as np
import pandas as pd

from .schema import DIMENSIONS, load_catalog, load_dimension_weights, rag_from_score

NEUTRAL = 70.0       # prior for unmeasured metrics when blending a dimension score
BAND_HEALTHY = 5.0   # team utilization: within +/-5 points of target is fully healthy


def metric_score(v: float, direction: str, target: float, warn: float, crit: float) -> float:
    """100 at/inside target, 60 at warning, 20 at critical, linear in between; continues to 0 one more warn-crit distance out."""
    if v is None or pd.isna(v):
        return np.nan
    if direction == "band":
        v, target, warn, crit = abs(v - target), BAND_HEALTHY, abs(warn - target), abs(crit - target)
        direction = "lower"
    if direction == "higher":
        v, target, warn, crit = -v, -target, -warn, -crit
    # now lower is better: target <= warn <= crit
    if v <= target:
        return 100.0
    if v <= warn:
        return 100 - 40 * (v - target) / max(warn - target, 1e-9)
    if v <= crit:
        return 60 - 40 * (v - warn) / max(crit - warn, 1e-9)
    return max(0.0, 20 - 20 * (v - crit) / max(crit - warn, 1e-9))


def project_catalog(master: dict) -> pd.DataFrame:
    """Catalog with this project's threshold overrides (SLAs or baseline calibration) applied."""
    cat = load_catalog().copy()
    cat[["target", "warning", "critical"]] = cat[["target", "warning", "critical"]].astype(float)
    cat["threshold_source"] = "default"
    for m, (t, w, c) in (master.get("thresholds") or {}).items():
        i = cat.index[cat.metric_id == m]
        if len(i):
            cat.loc[i, ["target", "warning", "critical"]] = [t, w, c]
            cat.loc[i, "threshold_source"] = "project SLA" if "calibration" not in master or m not in master["calibration"] else "calibrated"
    return cat


def score_sprints(sprints: pd.DataFrame, master: dict) -> pd.DataFrame:
    """Add <metric>__score columns, <dimension>__score columns and health_score / health_rag to a sprint table."""
    cat = project_catalog(master)
    wts = load_dimension_weights()
    s = sprints.copy()
    for r in cat.itertuples():
        s[f"{r.metric_id}__score"] = [metric_score(v, r.direction, r.target, r.warning, r.critical) for v in s[r.metric_id]]
    for d in DIMENSIONS:
        ms = cat[cat.dimension == d]
        num = sum(s[f"{m.metric_id}__score"].fillna(0) * m.weight for m in ms.itertuples())
        den = sum(s[f"{m.metric_id}__score"].notna() * m.weight for m in ms.itertuples())
        cov = den / ms.weight.sum()
        avg = num / den.replace(0, np.nan)
        # thin coverage is pulled toward a neutral 70 so one metric cannot swing a whole dimension
        s[f"{d}__score"] = np.where(den > 0, cov * avg + (1 - cov) * NEUTRAL, np.nan)
        s[f"{d}__coverage"] = cov
    num = sum(s[f"{d}__score"].fillna(0) * wts[d] for d in DIMENSIONS)
    den = sum(s[f"{d}__score"].notna() * wts[d] for d in DIMENSIONS)
    s["health_score"] = num / den.replace(0, np.nan)
    s["health_rag"] = s.health_score.map(rag_from_score)
    return s


def health_from_scores(scores: dict[str, float], catalog: pd.DataFrame) -> float:
    """Overall health from a {metric_id: score} dict using the same weighting as score_sprints (for what-if scenarios)."""
    wts = load_dimension_weights()
    num = den = 0.0
    for d in DIMENSIONS:
        ms = catalog[catalog.dimension == d]
        a = sum(scores[m.metric_id] * m.weight for m in ms.itertuples() if pd.notna(scores.get(m.metric_id)))
        b = sum(m.weight for m in ms.itertuples() if pd.notna(scores.get(m.metric_id)))
        if b > 0:
            num += wts[d] * a / b; den += wts[d]
    return num / den if den else float("nan")
