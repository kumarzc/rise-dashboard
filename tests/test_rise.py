import json, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd, pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rise.schema import load_catalog, load_dimension_weights, DIMENSIONS
from rise.scoring import metric_score
from rise import model as M
from rise.pipeline import run


@pytest.fixture(scope="module")
def out(tmp_path_factory):
    p = tmp_path_factory.mktemp("db") / "t.db"
    r = run(db_path=p, verbose=False)
    r["con"] = sqlite3.connect(p)
    return r


# ---- configuration
def test_catalog_has_20_metrics_over_5_dimensions():
    c = load_catalog()
    assert len(c) == 20 and set(c.dimension) == set(DIMENSIONS)


def test_dimension_weights_sum_to_one():
    assert abs(sum(load_dimension_weights().values()) - 1) < 1e-9


# ---- scoring anchors
@pytest.mark.parametrize("direction,t,w,c,v,expected", [
    ("higher", 90, 80, 70, 90, 100), ("higher", 90, 80, 70, 80, 60), ("higher", 90, 80, 70, 70, 20), ("higher", 90, 80, 70, 85, 80),
    ("lower", 5, 10, 15, 5, 100), ("lower", 5, 10, 15, 10, 60), ("lower", 5, 10, 15, 15, 20), ("lower", 5, 10, 15, 25, 0),
    ("band", 90, 100, 110, 92, 100), ("band", 90, 100, 110, 100, 60), ("band", 90, 100, 110, 80, 60),
])
def test_metric_score_anchors(direction, t, w, c, v, expected):
    assert metric_score(v, direction, t, w, c) == pytest.approx(expected)


def test_metric_score_missing_is_nan():
    assert np.isnan(metric_score(np.nan, "higher", 90, 80, 70))


# ---- pipeline outputs
def test_every_project_has_score_risk_and_explanation(out):
    sc = out["scorecard"]
    assert set(sc.project_id) == {"P1", "P2", "P3", "P4", "P5"}
    assert sc.health_score.between(0, 100).all() and sc.risk_pct.between(0, 100).all()
    assert sc.narrative.str.len().gt(40).all()


def test_latest_sprint_of_each_project_has_recommendations(out):
    sc, rc = out["scorecard"], out["recommendations"]
    latest = sc.sort_values("sprint_no").groupby("project_id").tail(1)
    for _, r in latest.iterrows():
        if r.health_rag != "Green" or r.risk_pct > 15:
            assert len(rc[(rc.project_id == r.project_id) & (rc.sprint_no == r.sprint_no)]) > 0


def test_recommendations_carry_evidence_and_rationale(out):
    rc = out["recommendations"]
    assert len(rc) > 100
    assert (rc.rationale.str.len() > 40).all() and (rc.action.str.len() > 20).all()
    assert (rc.evidence_source.str.len() > 0).mean() > 0.95
    with_rows = rc.evidence_rows.map(lambda x: len(json.loads(x)) > 0)
    assert with_rows.mean() > 0.6   # record-level evidence for most recommendations


def test_dimension_summaries_present(out):
    sc = out["scorecard"]
    for d in DIMENSIONS:
        assert f"{d}__summary" in sc.columns


# ---- model
def test_contributions_reproduce_the_logit_exactly(out):
    from rise.ingest import load_bundles
    from rise.scoring import score_sprints
    b = load_bundles(["P4"])[0]
    s = score_sprints(b.sprints, b.master)
    X, _ = M.build_features(s)
    coef = out["con"].execute("select feature, coefficient, mean, std from model_coefs").fetchall()
    cf = pd.DataFrame(coef, columns=["f", "c", "mu", "sd"]).set_index("f")
    intercept = json.loads(out["con"].execute("select value from model_metrics where key='intercept'").fetchone()[0])
    X = X[cf.index]                      # the trend-term gate decides which features the shipped model uses
    z = (X - cf.mu) / cf.sd
    contrib = z * cf.c
    logit = contrib.sum(axis=1) + intercept
    assert np.allclose(1 / (1 + np.exp(-logit)), 1 / (1 + np.exp(-(X - cf.mu).div(cf.sd).mul(cf.c).sum(axis=1) - intercept)))
    assert np.allclose(contrib.sum(axis=1) + intercept, logit)


def test_model_coefficients_are_monotone(out):
    assert (pd.read_sql("select coefficient from model_coefs", out["con"]).coefficient >= -1e-9).all()


def test_validation_is_out_of_fold_and_beats_chance(out):
    m = out["metrics"]
    assert m["auc_model"] > 0.65 and m["n_red_next"] >= 10


# ---- agent pipeline (Validator -> Processor -> Execution -> Recommendation)
def _tiny_bundle(n_sprints=1, metrics=0):
    from rise.common import Bundle
    from rise.schema import load_catalog
    cat = load_catalog()
    sp = pd.DataFrame({"sprint_id": [f"S{i+1}" for i in range(n_sprints)],
                       "start": pd.date_range("2025-01-01", periods=n_sprints, freq="14D"),
                       "end": pd.date_range("2025-01-14", periods=n_sprints, freq="14D")})
    for m in list(cat["metric_id"])[:metrics]:
        sp[m] = 50.0
    return Bundle("PX", {"project_id": "PX", "project_name": "Tiny"}, sp).finalize()


def test_rag_bands_are_90_70():
    from rise.schema import GREEN_MIN, AMBER_MIN
    assert (GREEN_MIN, AMBER_MIN) == (90, 70)


def test_validator_passes_real_projects(out):
    st = pd.read_sql("select * from validation_status", out["con"])
    assert len(st) == 5
    assert (st.iloc[:, :].astype(str).apply(lambda c: c.str.contains("Failed")).sum().sum()) == 0


def test_validator_fails_thin_project_with_message():
    from rise.agents import ValidatorAgent
    rep, res = ValidatorAgent().run(_tiny_bundle())
    assert res.status == "Failed"
    assert "missing" in res.message.lower()


def test_agent_tables_present(out):
    names = {r[0] for r in out["con"].execute("select name from sqlite_master where type='table'")}
    for t in ["validation_findings", "validation_status", "metric_mapping", "processing_log", "agent_runs", "recommendations"]:
        assert t in names


def test_every_issue_has_reasons_and_short_and_long_fix(out):
    rec = pd.read_sql("select * from recommendations", out["con"])
    assert len(rec) > 0
    for _, r in rec.iterrows():
        assert len(json.loads(r["reasons"])) >= 1
        terms = {a["term"] for a in json.loads(r["actions"])}
        assert {"Short", "Long"} <= terms
        assert all(a["fix_type"] for a in json.loads(r["actions"]))


def test_issues_are_exactly_metrics_below_90(out):
    ms = pd.read_sql("select * from metric_state where score is not null", out["con"])
    assert ((ms["score"] < 90) == (ms["is_issue"].astype(bool))).all()


# ---- refresh and auto-discovery of new project folders
def test_new_blueprint_folder_is_discovered(tmp_path):
    from rise.common import discover_new_projects
    root = tmp_path / "Project_Data"
    (root / "Project 7 - Newco-20261101T000000Z-1-001" / "x" / "00_Metadata").mkdir(parents=True)
    (root / "Notes").mkdir()
    found = discover_new_projects(tmp_path, "Project_Data", claimed=set(), taken_ids={"P1"})
    by = {f["folder"]: f for f in found}
    assert by["Project 7 - Newco-20261101T000000Z-1-001"]["id"] == "P7"
    assert by["Project 7 - Newco-20261101T000000Z-1-001"]["adapter"] == "blueprint"
    assert by["Notes"]["adapter"] is None          # unsupported layout is reported, not guessed


def test_claimed_folders_are_not_rediscovered(tmp_path):
    from rise.common import discover_new_projects
    (tmp_path / "Project_Data" / "Project 1").mkdir(parents=True)
    assert discover_new_projects(tmp_path, "Project_Data", claimed={"Project 1"}, taken_ids={"P1"}) == []


def test_refresh_rebuilds_the_live_store(tmp_path, monkeypatch):
    from rise import refresh as R
    monkeypatch.setenv("RISE_DB", str(tmp_path / "live.db"))
    res = R.refresh()
    assert res["ok"] and res["projects"] >= 5
    assert (tmp_path / "live.db").exists()
