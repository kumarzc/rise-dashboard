"""Agent 2 - Data Processor Agent.

Takes a project that passed validation and makes it analysable:
  1. Normalise   - order and de-duplicate sprints, coerce numbers, clip impossible values, align RAG labels.
  2. Semantic alignment / mapping - record, per standard metric, which source files and derivation fed it (measured, proxy, not available),
                    attach units, and resolve the thresholds that apply to this project (SLA, calibrated, default).
  3. Structure   - score every metric 0-100, roll up to dimensions and overall health (rise.scoring)."""
from __future__ import annotations
from dataclasses import dataclass, field
import numpy as np
import pandas as pd

from ..common import norm_rag
from ..schema import DIMENSIONS, SIGNED_METRICS
from ..scoring import project_catalog, score_sprints
from .base import AgentResult, Timer

PROXY_WORDS = ("proxy", "forecast", "snapshot", "estimated", "first review")


@dataclass
class ProcessedProject:
    project_id: str
    bundle: object
    scored: pd.DataFrame
    cat: pd.DataFrame
    mapping: pd.DataFrame
    log: list[str] = field(default_factory=list)


class DataProcessorAgent:
    name = "Data Processor Agent"

    def run(self, bundle, validation) -> tuple[ProcessedProject, AgentResult]:
        with Timer() as tm:
            log: list[str] = []
            s = bundle.sprints.copy()
            # 1. normalise ---------------------------------------------------
            n0 = len(s)
            s = s.sort_values("sprint_no").drop_duplicates("sprint_id", keep="last").reset_index(drop=True)
            if len(s) < n0:
                log.append(f"Removed {n0 - len(s)} duplicate sprint row(s).")
            cat = project_catalog(bundle.master)
            clipped = 0
            for r in cat.itertuples():
                if r.metric_id not in s:
                    continue
                s[r.metric_id] = pd.to_numeric(s[r.metric_id], errors="coerce")
                neg = (s[r.metric_id] < 0).sum() if r.metric_id not in SIGNED_METRICS else 0
                if neg:
                    s.loc[s[r.metric_id] < 0, r.metric_id] = 0.0
                    clipped += int(neg)
                if r.metric_id.endswith("_pct") and r.metric_id not in ("velocity_vs_runrate_pct", "scope_change_pct", "budget_variance_pct", "team_utilization_pct"):
                    big = (s[r.metric_id] > 100).sum()
                    if big:
                        s.loc[s[r.metric_id] > 100, r.metric_id] = 100.0
                        clipped += int(big)
            if clipped:
                log.append(f"Clipped {clipped} out-of-range value(s) (negatives to 0, percentages to 100).")
            if "label_rag" in s:
                s["label_rag"] = s.label_rag.map(lambda x: norm_rag(x) if pd.notna(x) else None)
                log.append(f"Aligned PMO health labels to Green/Amber/Red ({s.label_rag.notna().sum()} of {len(s)} sprints labelled).")
            # 2. mapping / semantic alignment ----------------------------------
            rows = []
            for r in cat.itertuples():
                n = int(s[r.metric_id].notna().sum()) if r.metric_id in s else 0
                src = bundle.sources.get(r.metric_id, "")
                if n == 0:
                    kind = "Not available"
                elif any(w in src.lower() for w in PROXY_WORDS) or n == 1:
                    kind = "Proxy / partial"
                else:
                    kind = "Measured"
                present = s.loc[s[r.metric_id].notna(), "sprint_id"] if r.metric_id in s else []
                rows.append(dict(project_id=bundle.project_id, metric_id=r.metric_id, metric=r.name, dimension=r.dimension, unit=r.unit, status=kind,
                                 sprints_with_data=n, sprints_total=len(s), first_sprint=(present.iloc[0] if n else ""), last_sprint=(present.iloc[-1] if n else ""),
                                 derivation=src or "Not derived: no source data", standard_definition=r.definition,
                                 target=r.target, warning=r.warning, critical=r.critical, threshold_source=r.threshold_source))
            mapping = pd.DataFrame(rows)
            log.append("Mapped source data to the standard 20-metric schema: " + ", ".join(f"{k} {v}" for k, v in mapping.status.value_counts().items()) + ".")
            nt = (mapping.threshold_source != "default").sum()
            if nt:
                log.append(f"Applied project-specific thresholds to {nt} metric(s) (SLA or calibrated to the project's own baseline).")
            # 3. structure / score -------------------------------------------
            scored = score_sprints(s, bundle.master)
            log.append(f"Scored {len(s)} sprints: 20 metrics, 5 dimensions, overall health.")
        res = AgentResult(self.name, bundle.project_id, "Completed", " ".join(log), dict(log=log, mapping=mapping.status.value_counts().to_dict()), tm.seconds)
        return ProcessedProject(bundle.project_id, bundle, scored, cat, mapping, log), res


COVERAGE_WORDS = {"Measured": "Measured", "Proxy / partial": "Proxy", "Not available": "Absent"}


def coverage_word(status: str) -> str:
    """Coverage-grid word for a metric_mapping status. Anything unrecognised counts as Absent (never upgraded to Measured)."""
    return COVERAGE_WORDS.get(status, "Absent")
# words in a data note that mark a metric as a proxy, and the terms a note uses to refer to each metric
NOTE_PROXY_WORDS = ("proxy", "derived", "forecast", "indicative", "text-mined", "personnel-only", "first review", "earned-vs-planned")
NOTE_METRIC_TERMS = {"velocity_vs_runrate_pct": ["velocity"], "story_completion_pct": ["story completion"], "scope_change_pct": ["scope change"],
                     "schedule_variance_days": ["schedule variance"], "budget_variance_pct": ["budget"], "commit_activity_pct": ["commit"],
                     "pr_cycle_time_hrs": ["pr_cycle", "pull request", "pull-request"], "code_issue_density": ["code issue", "issue density"],
                     "tech_debt_ratio_pct": ["tech debt", "tech-debt", "technical debt"], "defect_density_per_100sp": ["defect density"],
                     "defect_leakage_pct": ["leakage"], "test_coverage_pct": ["test coverage"], "automation_coverage_pct": ["automation"],
                     "team_utilization_pct": ["utilization", "utilisation"], "attrition_rate_pct": ["attrition"], "skill_gap_index": ["skill-gap", "skill gap"],
                     "resource_availability_pct": ["availability"], "escalation_score": ["escalation"], "complaint_score": ["complaint"],
                     "collaboration_index": ["collaboration"]}


def coverage_grid(mapping: pd.DataFrame, notes: pd.DataFrame) -> pd.DataFrame:
    """Measured / Proxy / Absent per project and metric. Starts from metric_mapping; a Measured metric becomes Proxy when one of the
    project's data notes names it together with a proxy word (e.g. 'Schedule variance is derived from ...'). Never upgrades a metric."""
    rows = []
    for r in mapping.itertuples():
        word, why = coverage_word(r.status), r.derivation
        if word == "Measured":
            terms = [r.metric_id] + NOTE_METRIC_TERMS.get(r.metric_id, [])
            for n in notes.loc[notes.project_id == r.project_id, "note"]:
                low = n.lower()
                if any(t in low for t in terms) and any(w in low for w in NOTE_PROXY_WORDS):
                    word, why = "Proxy", f"{r.derivation} | Data note: {n}"
                    break
        rows.append(dict(project_id=r.project_id, metric_id=r.metric_id, coverage=word, reason=why))
    return pd.DataFrame(rows, columns=["project_id", "metric_id", "coverage", "reason"])
