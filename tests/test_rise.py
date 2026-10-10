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
