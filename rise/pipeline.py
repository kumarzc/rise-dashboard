"""End-to-end pipeline, run as four agents:

    1. Validator Agent          - basic metadata / completeness checks, gaps shown on the dashboard
    2. Data Processor Agent     - normalise, semantically align to the 20-metric schema, score
    3. Execution agents (x5)    - Project, Development, Quality, Resource, Communication
    4. Recommendation Engine    - evidence-backed actions with fix type and short/long term

    python -m rise.pipeline            # all projects
"""
from __future__ import annotations
import argparse, json, pickle, warnings
from pathlib import Path
import numpy as np
import pandas as pd

from .schema import DIMENSIONS, load_dimension_weights, rag_from_score, AMBER_MIN
from .ingest import load_bundles, persist, connect, DB_PATH, DEPLOY_DB
from .model import train_and_validate, dimension_risk, band, FLAG_AT
from .knowledge import KnowledgeBase
from .agents import ValidatorAgent, DataProcessorAgent, orchestrate, RecommendationEngine, AgentResult
from .agents.base import Timer
from . import weekly
from datetime import datetime

warnings.filterwarnings("ignore")


def narrative(pid_name: str, sprint_id: str, row, risk: float, orch: dict, recs: list[dict]) -> str:
    h = row.health_score
    parts = [f"{pid_name} at {sprint_id}: health {h:.0f}/100 ({rag_from_score(h)}); {risk * 100:.0f}% risk of turning Red next sprint ({band(risk)})."]
    reps = orch["reports"]
    worst = sorted([r for r in reps.values() if pd.notna(r["score"])], key=lambda r: r["score"])[:2]
    if worst:
        parts.append("Weakest areas: " + ", ".join(f"{r['dimension']} ({r['score']:.0f})" for r in worst) + ".")
    if recs:
        r = recs[0]
        parts.append(f"Top issue: {r['metric_name']} ({r['severity']}). Suggested {r['term'].lower()}-term fix ({r['fix_type']}): {r['action']} (expected health +{r['expected_health_gain']:.1f}).")
    return " ".join(parts)


def latest_snapshot_rows(card: pd.DataFrame, mstate: pd.DataFrame) -> pd.DataFrame:
    """One row per project at its latest sprint: health, next-sprint Red risk, milestone risk (from schedule variance) and coverage
    (share of the 20 metrics with a measured value at that sprint)."""
    if card.empty:
        return pd.DataFrame(columns=weekly.COLS)
    rows = []
    for _, r in card.sort_values("sprint_no").groupby("project_id").tail(1).iterrows():
        m = mstate[(mstate.project_id == r.project_id) & (mstate.sprint_no == r.sprint_no)]
        sv = m[m.metric_id == "schedule_variance_days"]
        slip = float(sv.value.iloc[0]) if len(sv) and bool(sv.measured.iloc[0]) else np.nan
        mband = weekly.milestone_band(slip, float(sv.target.iloc[0]), float(sv.critical.iloc[0])) if len(sv) else "n/a"
        rows.append(dict(project_id=r.project_id, health_score=r.health_score, health_rag=r.health_rag, risk_pct=r.risk_pct, milestone_risk=mband,
                         milestone_slip_days=slip, coverage=float(m.measured.mean()) if len(m) else np.nan, sprint_no=int(r.sprint_no), sprint_id=r.sprint_id))
    return pd.DataFrame(rows)


def run(only: list[str] | None = None, db_path=None, verbose: bool = True, now: datetime | None = None, history_from=None) -> dict:
    """now: run time (decides the ISO week of the weekly snapshot). history_from: database to seed the weekly history from when the
    target store has none yet; defaults to the committed deploy copy for the default store."""
    log = print if verbose else (lambda *a, **k: None)
    now = now or datetime.now()
    runs: list[dict] = []
    log("Ingest")
    bundles = load_bundles(only)
    con = connect(db_path)
    seeded = weekly.seed_history(con, history_from if history_from is not None else (DEPLOY_DB if db_path is None else None))
    if seeded:
        log(f"   weekly history: {seeded} earlier snapshot row(s) restored")
    persist(bundles, con)
    wts = load_dimension_weights()

    log("Agent 1/4  Validator Agent")
    validator, reports, findings = ValidatorAgent(), {}, []
    for b in bundles:
        rep, res = validator.run(b)
        reports[b.project_id] = rep
        findings += rep.findings
        runs.append(res.row(1))
        log(f"   {b.project_id}: {rep.status}")
    passed = [b for b in bundles if reports[b.project_id].passed]

    log("Agent 2/4  Data Processor Agent")
    processor, processed = DataProcessorAgent(), {}
    for b in passed:
        pp, res = processor.run(b, reports[b.project_id])
        processed[b.project_id] = pp
        runs.append(res.row(2))
    for b in bundles:
        if not reports[b.project_id].passed:
            runs.append(AgentResult("Data Processor Agent", b.project_id, "Skipped", "Not run: " + reports[b.project_id].summary).row(2))

    log("Model: train + validate (leave-one-project-out)")
    scored = {pid: p.scored for pid, p in processed.items()}
    res = train_and_validate(scored)
    dimrisk = dimension_risk(scored, res["targets"])

    log("Agent 3/4  Execution agents (Project, Development, Quality, Resource, Communication)")
    kb = KnowledgeBase([d for b in bundles for d in b.docs])
    engine = RecommendationEngine(kb)
    card, mstate, drivers, recs_all = [], [], [], []
    for pid, pp in processed.items():
        b, s = pp.bundle, pp.scored
        ctx = dict(scored=s, cat=pp.cat, evidence=b.evidence, sources=b.sources, dim_risk=dimrisk[pid], dim_weights=wts)
        imp = res["feats"][pid][1]
        n_issues = 0
        with Timer() as tm_exec:
            orchs = [orchestrate(ctx, t) for t in range(len(s))]
        with Timer() as tm_rec:
            allrecs = [engine.recommend(pid, ctx, t, orchs[t]) for t in range(len(s))]
        for t in range(len(s)):
            row, orch, recs = s.iloc[t], orchs[t], allrecs[t]
            risk = float(res["oof"][pid].iloc[t])
            for r in recs:
                r["risk_pct"] = round(risk * 100, 1)
            recs_all += recs
            rec = dict(project_id=pid, sprint_no=int(row.sprint_no), sprint_id=row.sprint_id, start=str(row.get("start"))[:10], end=str(row.get("end"))[:10],
                       label_rag=row.label_rag, health_score=row.health_score, health_rag=row.health_rag, risk_pct=risk * 100, risk_band=band(risk),
                       early_warning=bool(risk >= FLAG_AT or row.health_score < AMBER_MIN), issue_count=len(orch["ranked"]),
                       narrative=narrative(b.master["name"], row.sprint_id, row, risk, orch, recs))
            for d in DIMENSIONS:
                rec[f"{d}__score"] = row[f"{d}__score"]
                rec[f"{d}__risk"] = dimrisk[pid].iloc[t][d] * 100 if pd.notna(dimrisk[pid].iloc[t][d]) else np.nan
                rec[f"{d}__coverage"] = orch["reports"][d]["coverage"]
                rec[f"{d}__issues"] = len(orch["reports"][d]["issues"])
                rec[f"{d}__summary"] = orch["reports"][d]["summary"]
            card.append(rec)
            for d, r in orch["reports"].items():
                for f in r["findings"]:
                    mstate.append(dict(project_id=pid, sprint_no=int(row.sprint_no), sprint_id=row.sprint_id, dimension=d, metric_id=f["metric_id"], name=f["name"], value=f["value"],
                                       unit=f["unit"], score=f["score"], status=f["status"], target=f["target"], warning=f["warning"], critical=f["critical"], threshold_source=f["threshold_source"],
                                       share_of_dimension_shortfall=f["share"], worsening=f["worsening"], delta_score_3=f["delta_score"], measured=f["measured"], is_issue=f["is_issue"],
                                       severity=f["severity"], source=f["source"]))
            c = res["contrib"][pid].iloc[t]
            im = imp.iloc[t]
            top = c[~im & (c > 0)].sort_values(ascending=False).head(6)
            for k, (feat, v) in enumerate(top.items(), 1):
                drivers.append(dict(project_id=pid, sprint_no=int(row.sprint_no), rank=k, feature=feat, contribution_logit=float(v), value=float(res["feats"][pid][0].iloc[t][feat])))
        last = orchs[-1]
        for d, r in last["reports"].items():
            runs.append(AgentResult(f"{d} Agent", pid, "Completed", r["summary"],
                                    dict(score=None if pd.isna(r["score"]) else round(float(r["score"]), 1), rag=r["rag"], issues=len(r["issues"]), coverage=round(float(r["coverage"]), 2), sprints=len(s)), tm_exec.seconds / 5).row(3))
        runs.append(AgentResult("Recommendation Engine", pid, "Completed",
                                f"{len(allrecs[-1])} issue(s) with recommended fixes at the latest sprint ({sum(len(r) for r in allrecs)} across all {len(s)} sprints).",
                                dict(latest_issues=len(allrecs[-1])), tm_rec.seconds).row(4))
    for b in bundles:
        if not reports[b.project_id].passed:
            runs.append(AgentResult("Execution agents", b.project_id, "Skipped", "Not run: project failed validation.").row(3))
            runs.append(AgentResult("Recommendation Engine", b.project_id, "Skipped", "Not run: project failed validation.").row(4))

    log("Agent 4/4  Recommendation Engine, then persist")
    cdf = pd.DataFrame(card)
    cdf.to_sql("scorecard", con, index=False, if_exists="replace")
    msdf = pd.DataFrame(mstate)
    msdf.to_sql("metric_state", con, index=False, if_exists="replace")
    snap = latest_snapshot_rows(cdf, msdf)
    if len(snap):
        y, w = weekly.write_snapshot(con, snap, now)
        log(f"   weekly snapshot: {len(snap)} project(s) for ISO week {y}-W{w:02d}")
    pd.DataFrame(drivers).to_sql("model_drivers", con, index=False, if_exists="replace")
    rdf = pd.DataFrame(recs_all)
    for c in ("reasons", "actions", "evidence_rows", "documents"):
        rdf[c] = rdf[c].map(lambda x: json.dumps(x, default=str))
    rdf.to_sql("recommendations", con, index=False, if_exists="replace")
    pd.DataFrame(findings, columns=["project_id", "severity", "code", "area", "message", "action"]).to_sql("validation_findings", con, index=False, if_exists="replace")
    pd.DataFrame([dict(project_id=p, status=r.status, passed=int(r.passed), summary=r.summary) for p, r in reports.items()]).to_sql("validation_status", con, index=False, if_exists="replace")
    if processed:
        pd.concat([p.mapping for p in processed.values()]).to_sql("metric_mapping", con, index=False, if_exists="replace")
        pd.DataFrame([dict(project_id=pid, step=i + 1, note=n) for pid, p in processed.items() for i, n in enumerate(p.log)]).to_sql("processing_log", con, index=False, if_exists="replace")
    pd.DataFrame(runs).to_sql("agent_runs", con, index=False, if_exists="replace")
    final = res["final"]
    pd.DataFrame({"feature": final["coef"].index, "coefficient": final["coef"].values, "mean": final["mu"].values, "std": final["sd"].values}).to_sql("model_coefs", con, index=False, if_exists="replace")
    pd.DataFrame([{"key": k, "value": json.dumps(v)} for k, v in res["metrics"].items()] + [{"key": "intercept", "value": json.dumps(final["intercept"])}]).to_sql("model_metrics", con, index=False, if_exists="replace")
    res["onsets"].to_sql("model_onsets", con, index=False, if_exists="replace") if len(res["onsets"]) else None
    res["eval"].reset_index(drop=True).to_sql("model_oof", con, index=False, if_exists="replace")
    model_path = Path(db_path or DB_PATH).parent / "model.pkl"      # next to the store being written (a refresh uses a temp dir)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    with open(model_path, "wb") as fh:
        pickle.dump(final, fh)
    con.commit(); con.close()
    log(f"Done. {len(cdf)} project-sprints scored, {len(rdf)} issue recommendations, {len(findings)} validation findings -> {db_path or DB_PATH}")
    return dict(metrics=res["metrics"], scorecard=cdf, recommendations=rdf, validation=reports, processed=processed)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    out = run(a.only)
    m = out["metrics"]
    print(f"\nValidation (leave-one-project-out): AUC {m['auc_model']:.2f} vs health-score-only {m['auc_health_score_only']:.2f}; "
          f"{m['onsets_flagged']}/{m['onsets']} Red onsets flagged ahead; false-alarm rate {m['false_alarm_rate'] * 100:.0f}%.")
