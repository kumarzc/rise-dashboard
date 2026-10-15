"""Agent 1 - Validator Agent (data ingestion check).

Runs on every project's ingested data BEFORE anything else. Projects are in progress, so most metrics are allowed to be empty:
this agent only blocks on the basics (identity, sprint calendar, a minimum amount of usable data). Everything else becomes a
visible "information missing" finding that the dashboard shows for that project, and the project continues down the pipeline."""
from __future__ import annotations
from dataclasses import dataclass, field
import numpy as np
import pandas as pd

from ..schema import DIMENSIONS, SIGNED_METRICS, load_catalog
from .base import AgentResult, Timer

MIN_SPRINTS_BLOCK = 1        # fewer sprint rows than this: fail
MIN_SPRINTS_WARN = 4         # fewer than this: trend and prediction are weak
MIN_METRICS_BLOCK = 3        # fewer measurable metrics than this overall: fail
MIN_DIMENSIONS_BLOCK = 2     # fewer dimensions with any data than this: fail
PCT_LIKE = ("_pct", "_index")


@dataclass
class ValidationReport:
    project_id: str
    status: str                                   # Passed | Passed with gaps | Failed
    passed: bool                                  # True = continue to the Data Processor Agent
    findings: list[dict] = field(default_factory=list)
    summary: str = ""

    def add(self, severity, code, area, message, action=""):
        self.findings.append(dict(project_id=self.project_id, severity=severity, code=code, area=area, message=message, action=action))


class ValidatorAgent:
    name = "Validator Agent"

    def run(self, bundle) -> tuple[ValidationReport, AgentResult]:
        with Timer() as tm:
            rep = self._validate(bundle)
        res = AgentResult(self.name, bundle.project_id, rep.status, rep.summary,
                          dict(errors=sum(f["severity"] == "error" for f in rep.findings), warnings=sum(f["severity"] == "warning" for f in rep.findings)), tm.seconds)
        return rep, res

    # ------------------------------------------------------------------
    def _validate(self, b) -> ValidationReport:
        rep = ValidationReport(b.project_id, "Passed", True)
        cat = load_catalog().set_index("metric_id")
        m, s = b.master or {}, b.sprints

        # ---- A. basic metadata checks (blocking)
        if not m.get("name") and not m.get("code"):
            rep.add("error", "META_ID", "Metadata", "Project name or code is missing.", "Provide the project master record (project id, name, client, dates).")
        for k, label in (("start", "start date"), ("methodology", "delivery methodology")):
            if not m.get(k):
                rep.add("warning", f"META_{k.upper()}", "Metadata", f"Project {label} is missing.", f"Add the project {label} to the project master data.")
        if s is None or len(s) < MIN_SPRINTS_BLOCK:
            rep.add("error", "NO_SPRINTS", "Metadata", "No sprint or iteration records were found, so the project cannot be tracked.", "Upload the sprint master / sprint report (sprint id, start and end dates, goal).")
            return self._finish(rep)
        if "sprint_id" not in s or s.sprint_id.isna().any() or s.sprint_id.duplicated().any():
            rep.add("error", "SPRINT_IDS", "Metadata", "Sprint identifiers are missing or duplicated.", "Give every sprint a unique id.")
        dated = s[["start", "end"]].notna().all(axis=1).mean() if {"start", "end"} <= set(s.columns) else 0.0
        if dated == 0:
            rep.add("error", "NO_DATES", "Metadata", "Sprint start and end dates are missing, so data cannot be placed on a timeline.", "Add start and end dates to the sprint master data.")
        elif dated < 0.8:
            rep.add("warning", "SOME_DATES", "Metadata", f"Only {dated * 100:.0f}% of sprints have start and end dates.", "Complete the dates in the sprint master data.")
        if len(s) < MIN_SPRINTS_WARN:
            rep.add("warning", "FEW_SPRINTS", "Metadata", f"Only {len(s)} sprint(s) of data: trends and the risk prediction will be weak.", "Predictions improve after about 4 sprints of history.")

        # ---- B. minimum usable data (blocking)
        mids = [c for c in cat.index if c in s.columns]
        pop = {c: int(s[c].notna().sum()) for c in mids}
        measured = [c for c, n in pop.items() if n > 0]
        dims_with_data = sorted({cat.loc[c, "dimension"] for c in measured})
        if len(measured) < MIN_METRICS_BLOCK or len(dims_with_data) < MIN_DIMENSIONS_BLOCK:
            rep.add("error", "TOO_LITTLE_DATA", "Data", f"Only {len(measured)} metric(s) across {len(dims_with_data)} dimension(s) could be calculated; at least {MIN_METRICS_BLOCK} metrics across {MIN_DIMENSIONS_BLOCK} dimensions are needed.",
                    "Upload sprint delivery data plus at least one of: defects, timesheets/allocation, escalations.")
            return self._finish(rep)

        # ---- C. gaps (non-blocking, shown on the dashboard)
        for d in DIMENSIONS:
            ms = cat[cat.dimension == d]
            have = [c for c in ms.index if pop.get(c, 0) > 0]
            missing = [c for c in ms.index if pop.get(c, 0) == 0]
            if not have:
                names = ", ".join(ms.loc[missing, "name"])
                src = "; ".join(sorted({str(x) for x in ms.source_artifacts.dropna()}))[:140]
                rep.add("warning", f"NO_{d.upper()}", d, f"{d}: no data available, so this dimension is not scored. Missing: {names}.", f"Provide {d.lower()} data (typical sources: {src}).")
            elif missing:
                names = ", ".join(ms.loc[missing, "name"])
                rep.add("info", f"PARTIAL_{d.upper()}", d, f"{d}: {len(have)} of {len(ms)} metrics available. Not available: {names}.", "Optional: provide the missing sources to improve coverage.")
        last_only = [c for c in measured if pop[c] == 1 and len(s) > 2]
        if last_only:
            rep.add("info", "SNAPSHOT_ONLY", "Data", "Only a single snapshot exists for: " + ", ".join(cat.loc[last_only, "name"]) + ". No trend is possible for these.", "Provide a history, not just the latest value.")
        lab = s["label_rag"].notna().mean() if "label_rag" in s else 0
        if lab == 0:
            rep.add("warning", "NO_LABEL", "Metadata", "No PMO RAG / health assessment is available for this project, so RISE cannot compare its score with the project team's own view.", "Provide the weekly RAG / health assessment.")
        if not b.docs:
            rep.add("info", "NO_DOCS", "Context", "No narrative documents (status reports, meeting notes, risk register): explanations will not cite project documents.", "Upload status reports or meeting notes.")
        bad = []
        for c in measured:
            v = s[c].dropna()
            if ((v < 0).any() and c not in SIGNED_METRICS) or ((v > 1000).any() and c.endswith(PCT_LIKE) and c not in SIGNED_METRICS):
                bad.append(cat.loc[c, "name"])
        if bad:
            rep.add("warning", "OUT_OF_RANGE", "Data", "Out-of-range values were found and will be clipped by the Data Processor: " + ", ".join(bad) + ".", "Check the source data for these metrics.")
        return self._finish(rep)

    @staticmethod
    def _finish(rep: ValidationReport) -> ValidationReport:
        errs = [f for f in rep.findings if f["severity"] == "error"]
        warns = [f for f in rep.findings if f["severity"] == "warning"]
        if errs:
            rep.status, rep.passed = "Failed", False
            rep.summary = "Information missing: " + " ".join(f["message"] for f in errs)
        elif warns:
            rep.status = "Passed with gaps"
            rep.summary = f"Basic checks passed; {len(warns)} gap(s) noted: " + " ".join(f["message"] for f in warns[:3])
        else:
            rep.status = "Passed"
            rep.summary = "Basic checks passed; no major gaps."
        return rep
