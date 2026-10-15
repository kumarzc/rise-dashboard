"""Agent 3 - Execution agents: one per domain (Project, Development, Quality, Resource, Communication) plus an orchestrator.

Each agent is deterministic and evidence-first. For its dimension it measures every metric's state and trend, finds the issues
(any metric below Green), explains WHY each is an issue, and points at the record-level evidence behind it."""
from __future__ import annotations
import numpy as np
import pandas as pd

from ..schema import DIMENSIONS, GREEN_MIN, AMBER_MIN, load_dimension_weights, rag_from_score
from ..knowledge import sprint_no
from .base import AgentResult, Timer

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


def severity(score: float) -> str:
    return "Critical" if score < 40 else "High" if score < AMBER_MIN else "Medium"


def _fmt(v, unit="") -> str:
    if pd.isna(v):
        return "n/a"
    return f"{v:.1f} {unit}".strip() if abs(v) < 1000 else f"{v:,.0f} {unit}".strip()


def explain(f: dict, dim_weight: float) -> list[str]:
    """Plain-language reasons why a metric is an issue, built only from the numbers and thresholds."""
    d = f["direction"]
    v, t, w, c = f["value"], f["target"], f["warning"], f["critical"]
    word = {"higher": "at least", "lower": "at most", "band": "close to"}[d]
    if f["score"] < 20:
        pos = "beyond the critical level"
    elif f["score"] < 60:
        pos = "between the warning and critical levels"
    else:
        pos = "short of target but inside the warning level"
    out = [f"{f['name']} is {_fmt(v, f['unit'])}. The target is {word} {t:g}, warning at {w:g}, critical at {c:g}: it is {pos} (metric score {f['score']:.0f}/100, {f['status']})."]
    if pd.notna(f["delta_score"]):
        dl = f["delta_score"]
        if dl <= -10:
            out.append(f"It is getting worse: the score fell {abs(dl):.0f} points over the last {TREND_LOOKBACK} sprints (recent values: {', '.join(str(x) for x in f['recent'] if x is not None)}).")
        elif dl >= 10:
            out.append(f"It is improving: the score rose {dl:.0f} points over the last {TREND_LOOKBACK} sprints, but is still below Green.")
        else:
            out.append(f"It has been persistent: the score changed only {abs(dl):.0f} points over the last {TREND_LOOKBACK} sprints.")
    out.append(f"It accounts for {f['share'] * 100:.0f}% of this dimension's shortfall; the dimension carries {dim_weight * 100:.0f}% of the overall health score.")
    src = f.get("source", "")
    if any(w_ in src.lower() for w_ in ("proxy", "forecast", "snapshot", "first review")):
        out.append("Data caveat: this value is a proxy or forecast, not a direct measurement (" + src[:120] + ").")
    return out


class DomainAgent:
    dimension = ""
    role = ""

    def assess(self, ctx: dict, t: int) -> dict:
        s, cat = ctx["scored"], ctx["cat"]
        ms = cat[cat.dimension == self.dimension]
        row = s.iloc[t]
        den = sum(m.weight for m in ms.itertuples() if pd.notna(row[f"{m.metric_id}__score"]))
        findings = []
        dw = ctx["dim_weights"][self.dimension]
        for m in ms.itertuples():
            sc = row[f"{m.metric_id}__score"]
            hist = s[m.metric_id].iloc[max(0, t - 3):t + 1]
            prev = s[f"{m.metric_id}__score"].iloc[t - TREND_LOOKBACK] if t >= TREND_LOOKBACK else np.nan
            f = dict(metric_id=m.metric_id, name=m.name, value=row[m.metric_id], unit=m.unit, score=sc, direction=m.direction,
                     target=m.target, warning=m.warning, critical=m.critical, threshold_source=m.threshold_source,
                     status=rag_from_score(sc) if pd.notna(sc) else "n/a",
                     delta_score=(sc - prev) if pd.notna(sc) and pd.notna(prev) else np.nan, recent=[None if pd.isna(x) else round(float(x), 2) for x in hist],
                     measured=bool(pd.notna(sc)), weight=m.weight,
                     share=(m.weight * (100 - sc) / 100 / den) if pd.notna(sc) and den else 0.0,
                     source=ctx["sources"].get(m.metric_id, ""))
            f["worsening"] = bool(pd.notna(f["delta_score"]) and f["delta_score"] <= -10)
            f["is_issue"] = bool(f["measured"] and sc < GREEN_MIN)
            f["severity"] = severity(sc) if f["is_issue"] else ""
            f["reasons"] = explain(f, dw) if f["is_issue"] else []
            findings.append(f)
        dscore = row[f"{self.dimension}__score"]
        risk = ctx["dim_risk"].iloc[t][self.dimension] if self.dimension in ctx["dim_risk"] else np.nan
        coverage = row.get(f"{self.dimension}__coverage", sum(f["measured"] for f in findings) / max(len(findings), 1))
        issues = sorted([f for f in findings if f["is_issue"]], key=lambda f: -f["share"])
        return dict(dimension=self.dimension, role=self.role, score=dscore, rag=rag_from_score(dscore), risk=risk, coverage=coverage,
                    findings=findings, drivers=issues[:4], issues=issues, summary=self._summary(dscore, risk, issues, coverage))

    def _summary(self, dscore, risk, issues, coverage) -> str:
        if pd.isna(dscore):
            return f"{self.dimension}: no measurable data in this dataset, so RISE gives no score or risk for it."
        t = f"{self.dimension} health {dscore:.0f}/100 ({rag_from_score(dscore)})"
        if pd.notna(risk):
            t += f", {risk * 100:.0f}% risk of the project turning Red next sprint on this dimension's signal"
        if issues:
            t += f". {len(issues)} issue(s): " + "; ".join(f"{f['name']} ({_fmt(f['value'], f['unit'])}{', worsening' if f['worsening'] else ''})" for f in issues[:3]) + "."
        else:
            t += ". No metric is below the Green line."
        if coverage < 1:
            t += f" Coverage {coverage * 100:.0f}% of metrics measured."
        return t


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
    """Run every domain agent for sprint position t and rank all issues across domains."""
    wts = load_dimension_weights()
    reports = {a.dimension: a.assess(ctx, t) for a in AGENTS}
    ranked = []
    for d, r in reports.items():
        for f in r["issues"]:
            f = dict(f); f["dimension"] = d
            f["priority"] = wts[d] * f["share"] * (1.5 if f["worsening"] else 1.0)
            ranked.append(f)
    ranked.sort(key=lambda f: -f["priority"])
    return dict(reports=reports, ranked=ranked)
