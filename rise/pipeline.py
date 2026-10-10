"""End-to-end pipeline: ingest -> normalise -> score -> predict -> agents -> recommend -> store.

    python -m rise.pipeline            # all projects
    python -m rise.pipeline --only P1  # (ingest/score one project; the model still trains on all)
"""
from __future__ import annotations
import argparse, json, pickle, sys, warnings
import numpy as np
import pandas as pd

from .schema import DIMENSIONS, load_dimension_weights, rag_from_score
from .ingest import load_bundles, persist, connect, DB_PATH
from .scoring import score_sprints, project_catalog
from .model import train_and_validate, dimension_risk, band, feature_names, FLAG_AT
from .knowledge import KnowledgeBase
from .agents import orchestrate
from .recommend import recommend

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
        parts.append(f"Top action: {r['action']} (addresses {r['metric_name']}; expected health +{r['expected_health_gain']:.1f}).")
    return " ".join(parts)


def run(only: list[str] | None = None, db_path=None, verbose: bool = True) -> dict:
    log = print if verbose else (lambda *a, **k: None)
    log("1/6 Ingest + normalise (adapters)")
    bundles = load_bundles()
    con = connect(db_path)
    persist(bundles, con)
    wts = load_dimension_weights()

    log("2/6 Score metrics and dimensions")
    scored = {b.project_id: score_sprints(b.sprints, b.master) for b in bundles}
    cats = {b.project_id: project_catalog(b.master) for b in bundles}

    log("3/6 Train + validate predictive model (leave-one-project-out)")
    res = train_and_validate(scored)
    dimrisk = dimension_risk(scored, res["targets"])

    log("4/6 Knowledge base (RAG index)")
    kb = KnowledgeBase([d for b in bundles for d in b.docs])

    log("5/6 Agents + recommendation engine")
    card, mstate, drivers, recs_all = [], [], [], []
    for b in bundles:
        pid, s = b.project_id, scored[b.project_id]
        ctx = dict(scored=s, cat=cats[pid], evidence=b.evidence, sources=b.sources, dim_risk=dimrisk[pid], dim_weights=wts)
        imp = res["feats"][pid][1]
        for t in range(len(s)):
            row = s.iloc[t]
            risk = float(res["oof"][pid].iloc[t])
            orch = orchestrate(ctx, t)
            recs = recommend(pid, ctx, t, orch, kb)
            for r in recs:
                r["risk_pct"] = round(risk * 100, 1)
            recs_all += recs
            rec = dict(project_id=pid, sprint_no=int(row.sprint_no), sprint_id=row.sprint_id, start=str(row.get("start"))[:10], end=str(row.get("end"))[:10],
                       label_rag=row.label_rag, health_score=row.health_score, health_rag=row.health_rag, risk_pct=risk * 100, risk_band=band(risk),
                       early_warning=bool(risk >= FLAG_AT or row.health_score < 55), narrative=narrative(b.master["name"], row.sprint_id, row, risk, orch, recs))
            for d in DIMENSIONS:
                rec[f"{d}__score"] = row[f"{d}__score"]
                rec[f"{d}__risk"] = dimrisk[pid].iloc[t][d] * 100 if pd.notna(dimrisk[pid].iloc[t][d]) else np.nan
                rec[f"{d}__coverage"] = orch["reports"][d]["coverage"]
                rec[f"{d}__summary"] = orch["reports"][d]["summary"]
            card.append(rec)
            for d, r in orch["reports"].items():
                for f in r["findings"]:
                    mstate.append(dict(project_id=pid, sprint_no=int(row.sprint_no), sprint_id=row.sprint_id, dimension=d, metric_id=f["metric_id"], name=f["name"], value=f["value"],
                                       unit=f["unit"], score=f["score"], status=f["status"], target=f["target"], warning=f["warning"], critical=f["critical"], threshold_source=f["threshold_source"],
                                       share_of_dimension_shortfall=f["share"], worsening=f["worsening"], delta_score_3=f["delta_score"], measured=f["measured"], source=f["source"]))
            c = res["contrib"][pid].iloc[t]
            im = imp.iloc[t]
            top = c[~im & (c > 0)].sort_values(ascending=False).head(6)
            for k, (feat, v) in enumerate(top.items(), 1):
                drivers.append(dict(project_id=pid, sprint_no=int(row.sprint_no), rank=k, feature=feat, contribution_logit=float(v), value=float(res["feats"][pid][0].iloc[t][feat])))

    log("6/6 Persist results")
    cdf = pd.DataFrame(card)
    cdf.to_sql("scorecard", con, index=False, if_exists="replace")
    pd.DataFrame(mstate).to_sql("metric_state", con, index=False, if_exists="replace")
    pd.DataFrame(drivers).to_sql("model_drivers", con, index=False, if_exists="replace")
    rdf = pd.DataFrame(recs_all)
    for c in ("alternatives", "evidence_rows", "documents"):
        rdf[c] = rdf[c].map(lambda x: json.dumps(x, default=str))
    rdf.to_sql("recommendations", con, index=False, if_exists="replace")
    final = res["final"]
    pd.DataFrame({"feature": final["coef"].index, "coefficient": final["coef"].values, "mean": final["mu"].values, "std": final["sd"].values}).to_sql("model_coefs", con, index=False, if_exists="replace")
    pd.DataFrame([{"key": k, "value": json.dumps(v)} for k, v in res["metrics"].items()] + [{"key": "intercept", "value": json.dumps(final["intercept"])}]).to_sql("model_metrics", con, index=False, if_exists="replace")
    res["onsets"].to_sql("model_onsets", con, index=False, if_exists="replace") if len(res["onsets"]) else None
    res["eval"].reset_index(drop=True).to_sql("model_oof", con, index=False, if_exists="replace")
    with open(DB_PATH.parent / "model.pkl", "wb") as fh:
        pickle.dump(final, fh)
    con.commit(); con.close()
    log(f"Done. {len(cdf)} project-sprints scored, {len(rdf)} recommendations -> {db_path or DB_PATH}")
    return dict(metrics=res["metrics"], scorecard=cdf, recommendations=rdf)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    out = run(a.only)
    m = out["metrics"]
    print(f"\nValidation (leave-one-project-out): AUC {m['auc_model']:.2f} vs health-score-only {m['auc_health_score_only']:.2f}; "
          f"{m['onsets_flagged']}/{m['onsets']} Red onsets flagged ahead; false-alarm rate {m['false_alarm_rate'] * 100:.0f}%.")
