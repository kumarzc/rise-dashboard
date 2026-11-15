"""Agent 4 - Recommendation Engine.

Turns the Execution agents' ranked issues into actions. Every issue gets: the reasons it is an issue, one or more indicative fixes
(each tagged with a fix type and Short/Long term), the expected health gain if the metric reached 'good', the record-level evidence,
and the project documents that talk about it (retrieved with the knowledge base, limited to what was known by that sprint)."""
from __future__ import annotations
import yaml
import pandas as pd

from ..schema import CONFIG
from ..scoring import health_from_scores
from .execution import evidence_rows

_PLAYBOOK = None
FIX_TYPES = ["Coding & engineering", "Resource change", "QA cycle & testing", "Process & planning", "Scope & change control",
             "Stakeholder & communication", "Tooling & automation", "Governance & escalation", "Training & skills", "Budget & finance"]
HORIZONS = ["This week", "Before release", "After release"]
TERM_TO_HORIZON = {"Short": "Before release", "Long": "After release"}


def horizon(action: dict) -> str:
    """Action horizon: an explicit `horizon` in the playbook wins; otherwise Short term -> Before release, Long term -> After release."""
    h = action.get("horizon")
    if h:
        if h not in HORIZONS:
            raise ValueError(f"Unknown horizon {h!r} in playbook.yaml; use one of {HORIZONS}")
        return h
    return TERM_TO_HORIZON[action["term"]]


def playbook() -> dict:
    global _PLAYBOOK
    if _PLAYBOOK is None:
        _PLAYBOOK = yaml.safe_load(open(CONFIG / "playbook.yaml", encoding="utf-8"))
    return _PLAYBOOK


class RecommendationEngine:
    name = "Recommendation Engine"

    def __init__(self, kb=None):
        self.kb = kb

    def recommend(self, project_id: str, ctx: dict, t: int, orch: dict) -> list[dict]:
        s, cat = ctx["scored"], ctx["cat"]
        row = s.iloc[t]
        sprint_idx, sprint_id = int(row.sprint_no), row.sprint_id
        base_scores = {m: row[f"{m}__score"] for m in cat.metric_id}
        base_health = health_from_scores(base_scores, cat)
        pb = playbook()
        out = []
        for rank, f in enumerate(orch["ranked"], 1):
            m = f["metric_id"]
            acts = pb.get(m, {}).get("actions", [])
            if not acts:
                continue
            what_if = dict(base_scores); what_if[m] = max(f["score"], 90.0)
            gain = health_from_scores(what_if, cat) - base_health
            docs = self.kb.search(project_id, f"{f['name']} {pb[m].get('keywords', '')}", sprint_idx, k=2) if self.kb else []
            ev = evidence_rows(ctx["evidence"].get(m), sprint_idx, sprint_id, n=5)
            actions = [dict(action=a["action"], fix_type=a["fix_type"], term=a["term"], horizon=horizon(a), owner=a["owner"], effort=a["effort"]) for a in acts]
            primary = next((a for a in actions if a["term"] == "Short"), actions[0])
            out.append(dict(project_id=project_id, sprint_no=sprint_idx, sprint_id=sprint_id, priority=rank, dimension=f["dimension"], metric_id=m, metric_name=f["name"],
                            metric_value=float(f["value"]), metric_score=float(f["score"]), status=f["status"], severity=f["severity"], worsening=bool(f["worsening"]),
                            reasons=f["reasons"], rationale=" ".join(f["reasons"][:1] + f["reasons"][2:3]),
                            actions=actions, action=primary["action"], fix_type=primary["fix_type"], term=primary["term"], horizon=primary["horizon"], owner=primary["owner"], effort=primary["effort"],
                            expected_health_gain=round(float(gain), 1), evidence_source=ctx["sources"].get(m, ""), evidence_rows=ev, documents=docs))
        return out
