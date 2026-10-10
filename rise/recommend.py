"""Recommendation engine: turn ranked, evidence-backed drivers into specific mitigation actions."""
from __future__ import annotations
import yaml
import numpy as np
import pandas as pd

from .schema import CONFIG
from .scoring import health_from_scores
from .agents import evidence_rows

_PLAYBOOK = None


def playbook() -> dict:
    global _PLAYBOOK
    if _PLAYBOOK is None:
        _PLAYBOOK = yaml.safe_load(open(CONFIG / "playbook.yaml", encoding="utf-8"))
    return _PLAYBOOK


def recommend(project_id: str, ctx: dict, t: int, orch: dict, kb, top_n: int = 5) -> list[dict]:
    s, cat = ctx["scored"], ctx["cat"]
    row = s.iloc[t]
    sprint_idx, sprint_id = int(row.sprint_no), row.sprint_id
    base_scores = {m: row[f"{m}__score"] for m in cat.metric_id}
    base_health = health_from_scores(base_scores, cat)
    pb = playbook()
    out = []
    for rank, f in enumerate(orch["ranked"][:top_n], 1):
        m = f["metric_id"]
        plan = pb.get(m, {})
        acts = plan.get("actions", [])
        if not acts:
            continue
        what_if = dict(base_scores); what_if[m] = max(f["score"], 80.0)
        gain = health_from_scores(what_if, cat) - base_health
        query = f"{f['name']} {plan.get('keywords', '')}"
        docs = kb.search(project_id, query, sprint_idx, k=2) if kb else []
        ev = evidence_rows(ctx["evidence"].get(m), sprint_idx, sprint_id, n=4)
        trend = "worsening" if f["worsening"] else "stable/slightly changing"
        rationale = (f"{f['name']} is {f['value']:.1f} {f['unit']} against a target of {f['target']:g} (warning {f['warning']:g}, critical {f['critical']:g}); "
                     f"metric score {f['score']:.0f}/100 ({f['status']}), {trend} over the last 3 sprints. It accounts for {f['share'] * 100:.0f}% of the {f['dimension']} shortfall, "
                     f"which carries {ctx['dim_weights'][f['dimension']] * 100:.0f}% of the overall health score.")
        out.append(dict(project_id=project_id, sprint_no=sprint_idx, sprint_id=sprint_id, priority=rank, dimension=f["dimension"], metric_id=m, metric_name=f["name"],
                        metric_value=float(f["value"]), metric_score=float(f["score"]), status=f["status"], worsening=bool(f["worsening"]),
                        action=acts[0]["action"], owner=acts[0]["owner"], effort=acts[0]["effort"], horizon=acts[0]["horizon"],
                        alternatives=[a["action"] for a in acts[1:]],
                        expected_health_gain=round(float(gain), 1), rationale=rationale,
                        evidence_source=ctx["sources"].get(m, ""), evidence_rows=ev, documents=docs))
    return out
