"""Execution engine: one agent per domain plus an orchestrator.

Each agent is deterministic and evidence-first: it reads its dimension's metrics, measures state, trend and driver share, and
points at the record-level evidence. Retrieval (knowledge.py) and the playbook (recommend.py) add context and actions."""
from __future__ import annotations
import numpy as np
import pandas as pd

from .schema import DIMENSIONS, load_dimension_weights, rag_from_score
from .scoring import project_catalog
from .knowledge import sprint_no

TREND_LOOKBACK = 3


def evidence_rows(df: pd.DataFrame | None, sprint_idx: int, sprint_id: str, n: int = 5) -> list[dict]:
    """Record-level rows behind a metric for the given sprint (falls back to the most recent rows up to that sprint)."""
    if df is None or len(df) == 0:
        return []
    d = df.copy()
    col = next((c for c in ("sprint_id", "Sprint", "sprint") if c in d.columns), None)
    if col is not None:
        no = d[col].map(sprint_no)
        cur = d[no == sprint_idx]
        rows = cur if len(cur) else d[no <= sprint_idx].tail(n)
    else:
        rows = d.tail(n)
    rows = rows.head(n).astype(object).where(rows.head(n).notna(), None)
    return [{k: (str(v)[:160] if v is not None else None) for k, v in r.items()} for r in rows.to_dict("records")]


class DomainAgent:
    dimension = ""
    role = ""

    def assess(self, ctx: dict, t: int) -> dict:
        """ctx: scored (DataFrame), cat (project catalog), evidence, dim_risk (DataFrame), sources. t = row position of the sprint."""
        s, cat = ctx["scored"], ctx["cat"]
        ms = cat[cat.dimension == self.dimension]
        row = s.iloc[t]
        den = sum(m.weight for m in ms.itertuples() if pd.notna(row[f"{m.metric_id}__score"]))
        findings = []
        for m in ms.itertuples():
            sc = row[f"{m.metric_id}__score"]
            hist = s[m.metric_id].iloc[max(0, t - 3):t + 1]
            prev = s[f"{m.metric_id}__score"].iloc[t - TREND_LOOKBACK] if t >= TREND_LOOKBACK else np.nan
            f = dict(metric_id=m.metric_id, name=m.name, value=row[m.metric_id], unit=m.unit, score=sc, direction=m.direction,
                     target=m.target, warning=m.warning, critical=m.critical, threshold_source=m.threshold_source,
                     status=("n/a" if pd.isna(sc) else "Green" if sc >= 75 else "Amber" if sc >= 55 else "Red"),
                     delta_score=(sc - prev) if pd.notna(sc) and pd.notna(prev) else np.nan, recent=[None if pd.isna(x) else round(float(x), 2) for x in hist],
                     measured=bool(pd.notna(sc)), weight=m.weight,
                     share=(m.weight * (100 - sc) / 100 / den) if pd.notna(sc) and den else 0.0,
                     source=ctx["sources"].get(m.metric_id, ""))
            f["worsening"] = bool(pd.notna(f["delta_score"]) and f["delta_score"] <= -10)
            findings.append(f)
        dscore = row[f"{self.dimension}__score"]
        risk = ctx["dim_risk"].iloc[t][self.dimension] if self.dimension in ctx["dim_risk"] else np.nan
        coverage = sum(f["measured"] for f in findings) / max(len(findings), 1)
        top = sorted([f for f in findings if f["measured"] and f["score"] < 75], key=lambda f: -f["share"])
        return dict(dimension=self.dimension, role=self.role, score=dscore, rag=rag_from_score(dscore), risk=risk, coverage=coverage,
                    findings=findings, drivers=top[:4],
                    summary=self._summary(dscore, risk, top, coverage))

    def _summary(self, dscore, risk, top, coverage) -> str:
        if pd.isna(dscore):
            return f"{self.dimension}: no measurable data in this dataset, so RISE gives no score or risk for it."
        t = f"{self.dimension} health {dscore:.0f}/100 ({rag_from_score(dscore)})"
        if pd.notna(risk):
            t += f", {risk * 100:.0f}% risk of the project turning Red next sprint on this dimension's signal"
        if top:
            t += ". Main drivers: " + "; ".join(f"{f['name']} ({_fmt(f['value'], f['unit'])}{', worsening' if f['worsening'] else ''})" for f in top[:3]) + "."
        else:
            t += ". No metric is below the Green line."
        if coverage < 1:
            t += f" Coverage {coverage * 100:.0f}% of metrics measured."
        return t


def _fmt(v, unit) -> str:
    if pd.isna(v):
        return "n/a"
    return f"{v:.1f} {unit}".strip() if abs(v) < 1000 else f"{v:,.0f} {unit}".strip()


class ProjectAgent(DomainAgent):
    dimension, role = "Project", "Schedule, scope, budget and delivery pace vs plan"


class DevelopmentAgent(DomainAgent):
    dimension, role = "Development", "Engineering activity and code health"


class QualityAgent(DomainAgent):
    dimension, role = "Quality", "Defects, leakage and test coverage"


class ResourceAgent(DomainAgent):
    dimension, role = "Resource", "Utilisation, attrition, skills and availability"


class CommunicationAgent(DomainAgent):
    dimension, role = "Communication", "Escalations, complaints and collaboration"


AGENTS = [ProjectAgent(), DevelopmentAgent(), QualityAgent(), ResourceAgent(), CommunicationAgent()]


def orchestrate(ctx: dict, t: int) -> dict:
    """Run every domain agent for sprint position t and combine into one picture."""
    wts = load_dimension_weights()
    reports = {a.dimension: a.assess(ctx, t) for a in AGENTS}
    findings = []
    for d, r in reports.items():
        for f in r["findings"]:
            if f["measured"] and f["score"] < 75:
                f = dict(f); f["dimension"] = d
                f["priority"] = wts[d] * f["share"] * (1.5 if f["worsening"] else 1.0)
                findings.append(f)
    findings.sort(key=lambda f: -f["priority"])
    return dict(reports=reports, ranked=findings)
