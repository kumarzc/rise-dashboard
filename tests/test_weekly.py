"""Weekly history, executive summary, weekly email and the adopted review items (gate, milestone risk, coverage grid,
thin-data flag, determinism, action horizons)."""
import json, re, sqlite3, sys
from datetime import date, datetime
from pathlib import Path
import numpy as np, pandas as pd, pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rise import weekly
from rise.pipeline import run

W10_MON, W10_THU, W11_TUE = datetime(2026, 3, 2, 9), datetime(2026, 3, 5, 18), datetime(2026, 3, 10, 8)   # ISO 2026-W10, W10, W11


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    """Three pipeline runs into one store: twice in ISO week 10, once in week 11."""
    p = tmp_path_factory.mktemp("weekly") / "w.db"
    r1 = run(db_path=p, verbose=False, now=W10_MON)
    snap_after_1 = weekly.load_history(sqlite3.connect(p))
    r2 = run(db_path=p, verbose=False, now=W10_THU)
    snap_after_2 = weekly.load_history(sqlite3.connect(p))
    r3 = run(db_path=p, verbose=False, now=W11_TUE)
    return dict(path=p, r1=r1, r2=r2, r3=r3, after1=snap_after_1, after2=snap_after_2, after3=weekly.load_history(sqlite3.connect(p)))


# ---- Part 1: weekly history
def test_two_runs_in_one_iso_week_leave_one_row_per_project(runs):
    h = runs["after2"]
    assert set(zip(h.iso_year, h.iso_week)) == {(2026, 10)}
    assert h.groupby("project_id").size().eq(1).all() and len(h) == 5
    assert (h.run_timestamp == W10_THU.isoformat(timespec="seconds")).all()     # the later run replaced the week


def test_next_week_adds_rows_without_changing_the_earlier_week(runs):
    h = runs["after3"]
    assert len(h) == 10 and set(zip(h.iso_year, h.iso_week)) == {(2026, 10), (2026, 11)}
    w10_before = runs["after2"].sort_values("project_id").reset_index(drop=True)
    w10_after = h[h.iso_week == 10].sort_values("project_id").reset_index(drop=True)
    pd.testing.assert_frame_equal(w10_before, w10_after)


def test_change_is_blank_when_there_is_no_previous_week(runs):
    first = weekly.latest_week(runs["after2"])
    assert first.wow_change.isna().all()
    assert (first.wow_change.map(weekly.fmt_change) == "").all()
    second = weekly.latest_week(runs["after3"])
    assert second.wow_change.notna().all()       # same inputs, so the change is exactly 0
    assert np.allclose(second.wow_change, 0.0)


def test_change_skips_a_missing_week_instead_of_filling_it():
    h = pd.DataFrame(dict(iso_year=[2026, 2026], iso_week=[8, 10], project_id=["P1", "P1"], health_score=[80.0, 85.0]))
    out = weekly.with_week_on_week(h)
    assert out.wow_change.isna().all()            # W9 missing: W10 has no previous week, nothing is interpolated


def test_change_across_the_iso_year_boundary():
    h = pd.DataFrame(dict(iso_year=[2026, 2027], iso_week=[53, 1], project_id=["P1", "P1"], health_score=[80.0, 84.2]))
    assert weekly.previous_iso_week(2027, 1) == (2026, 53)
    assert weekly.with_week_on_week(h).wow_change.iloc[1] == pytest.approx(4.2)


def test_change_format_pairs_sign_arrow_and_word():
    assert weekly.fmt_change(4.24) == "+4.2 ▲" and weekly.change_word(4.24) == "up"
    assert weekly.fmt_change(-3.1) == "-3.1 ▼" and weekly.change_word(-3.1) == "down"
    assert weekly.fmt_change(np.nan) == "" and weekly.change_word(np.nan) == ""


def test_snapshot_survives_the_table_rebuild_and_history_is_seeded(tmp_path, runs):
    con = sqlite3.connect(tmp_path / "fresh.db")
    assert weekly.seed_history(con, runs["path"]) == 10
    assert weekly.seed_history(con, runs["path"]) == 0            # never seeds twice
    assert len(weekly.load_history(con)) == 10


def test_export_deploy_ships_weekly_snapshots(runs, tmp_path, monkeypatch):
    from rise import export_deploy as E
    monkeypatch.setattr(E, "DB_PATH", runs["path"]); monkeypatch.setattr(E, "DEPLOY_DB", tmp_path / "deploy.db")
    E.main()
    d = sqlite3.connect(tmp_path / "deploy.db")
    assert d.execute("select count(*) from weekly_snapshots").fetchone()[0] == 10
    assert not [r for r in d.execute("select name from sqlite_master where name like 'raw__%'")]


def test_refresh_keeps_the_weekly_history(tmp_path, monkeypatch):
    from rise import refresh as R
    live = tmp_path / "live.db"
    con = sqlite3.connect(live)
    weekly.write_snapshot(con, pd.DataFrame([dict(project_id="P1", health_score=81.0, health_rag="Amber", risk_pct=10.0, milestone_risk="Low",
                                                  milestone_slip_days=0.0, coverage=0.9, sprint_no=1, sprint_id="S1")]), datetime(2025, 1, 6))
    con.close()
    monkeypatch.setenv("RISE_DB", str(live))
    assert R.refresh()["ok"]
    h = weekly.load_history(sqlite3.connect(live))
    assert ((h.iso_year == 2025) & (h.iso_week == 2) & (h.project_id == "P1")).sum() == 1
    assert len(h) == 6


def test_refresh_works_without_a_local_store_folder(tmp_path, monkeypatch):
    """On Render data/store/ does not exist (gitignored); a refresh must not write anything there."""
    from rise import refresh as R, pipeline as P
    missing = tmp_path / "no_store" / "rise.db"
    monkeypatch.setattr(P, "DB_PATH", missing)
    monkeypatch.setenv("RISE_DB", str(tmp_path / "live.db"))
    r = R.refresh()
    assert r["ok"], r["message"]
    assert not missing.parent.exists()


# ---- Part 2 / Part 4: executive table, milestone risk, thin-data flag
def test_executive_table_has_one_row_per_project_and_no_zero_for_missing(runs):
    et = weekly.executive_table(sqlite3.connect(runs["path"]))
    assert len(et) == 5 and et.project_id.is_unique
    assert set(et.milestone_risk) <= {"Low", "Medium", "High", "n/a"}
    assert (et.milestone_text[et.milestone_risk == "n/a"] == "n/a").all()


def test_milestone_band_uses_project_thresholds_and_never_fills_in():
    assert weekly.milestone_band(0, 0, 14) == "Low"
    assert weekly.milestone_band(-3, 0, 14) == "Low"           # ahead of schedule
    assert weekly.milestone_band(14, 0, 14) == "Medium"
    assert weekly.milestone_band(15, 0, 14) == "High"
    assert weekly.milestone_band(np.nan, 0, 14) == "n/a"


def test_milestone_risk_matches_schedule_variance_at_latest_sprint(runs):
    h = runs["after1"].set_index("project_id")
    ms = pd.read_sql("select * from metric_state where metric_id='schedule_variance_days'", sqlite3.connect(runs["path"]))
    for pid, r in h.iterrows():
        m = ms[(ms.project_id == pid) & (ms.sprint_no == r.sprint_no)].iloc[0]
        if not m.measured:
            assert r.milestone_risk == "n/a" and pd.isna(r.milestone_slip_days)
        else:
            assert r.milestone_slip_days == pytest.approx(m.value)
            assert r.milestone_risk == weekly.milestone_band(m.value, m.target, m.critical)


def test_thin_data_flag_below_half_coverage():
    assert weekly.thin_data_note(0.35) == "Thin data: 35% coverage. Missing fields lower the score; nothing is filled in."
    assert weekly.thin_data_note(0.5) is None and weekly.thin_data_note(0.9) is None
    assert weekly.thin_data_note(np.nan) is None


def test_coverage_is_share_of_measured_metrics(runs):
    h = runs["after1"].set_index("project_id")
    ms = pd.read_sql("select project_id, sprint_no, measured from metric_state", sqlite3.connect(runs["path"]))
    for pid, r in h.iterrows():
        m = ms[(ms.project_id == pid) & (ms.sprint_no == r.sprint_no)]
        assert len(m) == 20
        assert r.coverage == pytest.approx(m.measured.astype(bool).mean())


# ---- Part 3: weekly email
def _cfg(tmp_path):
    p = tmp_path / "recipients.yaml"
    p.write_text("dashboard_url: https://example.invalid/rise/\nrecipients:\n  - someone@example.invalid\n", encoding="utf-8")
    return p


def test_email_body_has_title_and_one_row_per_project(runs, tmp_path, monkeypatch):
    from rise import weekly_report as WR
    for k in WR.SMTP_VARS:
        monkeypatch.delenv(k, raising=False)
    res = WR.main(db_path=runs["path"], day=date(2026, 3, 10), outbox=tmp_path / "out", config_path=_cfg(tmp_path))
    body = res["path"].read_text(encoding="utf-8")
    assert res["subject"] == "RISE - Weekly Project Health Dashboard 2026-03-10"
    assert "<h1" in body and res["subject"] in body
    assert body.count("<tr><td") == 5
    for pid in ["P1", "P2", "P3", "P4", "P5"]:
        assert f"page=Project&amp;pid={pid}" in body


def test_email_body_has_no_password_and_no_template_text(runs, tmp_path, monkeypatch):
    from rise import weekly_report as WR
    monkeypatch.setenv("RISE_PASSWORD", "dash-pw-Zq81")
    monkeypatch.setenv("RISE_SMTP_PASSWORD", "smtp-pw-Kx42")
    monkeypatch.delenv("RISE_SMTP_HOST", raising=False)
    body = WR.main(db_path=runs["path"], day=date(2026, 3, 10), outbox=tmp_path / "out", config_path=_cfg(tmp_path))["path"].read_text(encoding="utf-8")
    assert "dash-pw-Zq81" not in body and "smtp-pw-Kx42" not in body and "password" not in body.lower()
    assert not re.search(r"\{[^}]*\}|\$\{|\{\{|<\?|\bnan\b|\bNone\b", body)


def test_no_smtp_settings_means_nothing_sent_and_html_written(runs, tmp_path, monkeypatch, capsys):
    from rise import weekly_report as WR
    for k in WR.SMTP_VARS:
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(WR.smtplib, "SMTP", lambda *a, **k: pytest.fail("SMTP must not be contacted"))
    res = WR.main(db_path=runs["path"], day=date(2026, 3, 10), outbox=tmp_path / "out", config_path=_cfg(tmp_path))
    assert res["sent"] is False and (tmp_path / "out" / "2026-03-10.html").exists()
    assert "Email not sent: SMTP settings missing" in capsys.readouterr().out


def test_partial_smtp_settings_do_not_send(runs, tmp_path, monkeypatch):
    from rise import weekly_report as WR
    for k in WR.SMTP_VARS:
        monkeypatch.setenv(k, "x")
    monkeypatch.delenv("RISE_SMTP_FROM")
    monkeypatch.setattr(WR.smtplib, "SMTP", lambda *a, **k: pytest.fail("SMTP must not be contacted"))
    assert WR.main(db_path=runs["path"], day=date(2026, 3, 10), outbox=tmp_path / "out", config_path=_cfg(tmp_path))["sent"] is False


def test_smtp_send_uses_starttls_and_login(runs, tmp_path, monkeypatch):
    from rise import weekly_report as WR
    calls = []

    class FakeSMTP:
        def __init__(self, host, port, timeout=None): calls.append(("connect", host, port))
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def starttls(self): calls.append(("starttls",))
        def login(self, u, p): calls.append(("login", u))
        def send_message(self, m): calls.append(("send", m["Subject"], m["To"]))
    env = dict(RISE_SMTP_HOST="smtp.example.invalid", RISE_SMTP_PORT="587", RISE_SMTP_USER="u", RISE_SMTP_PASSWORD="p", RISE_SMTP_FROM="rise@example.invalid")
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(WR.smtplib, "SMTP", FakeSMTP)
    res = WR.main(db_path=runs["path"], day=date(2026, 3, 10), outbox=tmp_path / "out", config_path=_cfg(tmp_path))
    assert res["sent"] is True
    assert [c[0] for c in calls] == ["connect", "starttls", "login", "send"]
    assert calls[-1][1] == "RISE - Weekly Project Health Dashboard 2026-03-10" and calls[-1][2] == "someone@example.invalid"


def test_recipients_config_is_present():
    from rise import weekly_report as WR
    cfg = WR.load_config()
    assert cfg["dashboard_url"] == "https://rise-dashboard-0h6f.onrender.com/"
    assert cfg["recipients"] == ["kumarswamy.c@gmail.com"]


# ---- Part 4: trend gate, coverage grid, determinism, horizons
def test_trend_gate_reports_both_aucs_and_ships_the_right_model(runs):
    m = runs["r1"]["metrics"]
    assert {"auc_with_trend", "auc_without_trend", "trend_terms_kept"} <= set(m)
    kept = m["auc_with_trend"] - m["auc_without_trend"] > 0.01
    assert m["trend_terms_kept"] == kept
    assert m["auc_model"] == pytest.approx(m["auc_with_trend"] if kept else m["auc_without_trend"])
    feats = set(pd.read_sql("select feature from model_coefs", sqlite3.connect(runs["path"])).feature)
    assert any(f.startswith("trend__") for f in feats) == kept


def test_coverage_grid_words():
    from rise.agents.processor import coverage_word
    assert coverage_word("Measured") == "Measured" and coverage_word("Proxy / partial") == "Proxy" and coverage_word("Not available") == "Absent"
    assert coverage_word("something new") == "Absent"


def test_coverage_grid_covers_every_project_and_metric(runs):
    mp = pd.read_sql("select project_id, metric_id, status from metric_mapping", sqlite3.connect(runs["path"]))
    assert len(mp) == 5 * 20 and not mp.duplicated(["project_id", "metric_id"]).any()
    from rise.agents.processor import COVERAGE_WORDS
    assert set(mp.status) <= set(COVERAGE_WORDS)


def test_pipeline_is_deterministic(runs):
    for key in ("scorecard", "recommendations"):
        a = runs["r1"][key].reset_index(drop=True)
        b = runs["r2"][key].reset_index(drop=True)
        pd.testing.assert_frame_equal(a, b)
    con = sqlite3.connect(runs["path"])
    assert pd.read_sql("select * from weekly_snapshots where iso_week=10", con).drop(columns="run_timestamp").equals(
        pd.read_sql("select * from weekly_snapshots where iso_week=11", con).drop(columns=["run_timestamp"]).assign(iso_week=10))


def test_action_horizons():
    from rise.agents.recommender import horizon, playbook, HORIZONS
    assert horizon({"term": "Short"}) == "Before release"
    assert horizon({"term": "Long"}) == "After release"
    assert horizon({"term": "Short", "horizon": "This week"}) == "This week"
    with pytest.raises(ValueError):
        horizon({"term": "Short", "horizon": "Someday"})
    for m, v in playbook().items():
        for a in v["actions"]:
            assert horizon(a) in HORIZONS


def test_recommendations_carry_a_horizon(runs):
    rc = runs["r1"]["recommendations"]
    assert rc.horizon.isin(["This week", "Before release", "After release"]).all()
    for acts in rc.actions.head(50):
        for a in json.loads(acts):
            assert a["horizon"] == {"Short": "Before release", "Long": "After release"}.get(a["term"], a["horizon"])


def test_coverage_grid_marks_a_measured_metric_proxy_when_a_data_note_says_so():
    from rise.agents.processor import coverage_grid
    mp = pd.DataFrame(dict(project_id=["PX"] * 4, metric_id=["schedule_variance_days", "defect_density_per_100sp", "commit_activity_pct", "attrition_rate_pct"],
                           status=["Measured", "Measured", "Not available", "Proxy / partial"], derivation=["d1", "d2", "d3", "d4"]))
    notes = pd.DataFrame(dict(project_id=["PX", "PX", "PY"], note=["Schedule variance is derived from points.", "Story points exist only for sprints 3-7, so defect density is blank for S1-S2.",
                                                                   "Attrition is a proxy."]))
    g = coverage_grid(mp, notes).set_index("metric_id").coverage
    assert g["schedule_variance_days"] == "Proxy"
    assert g["defect_density_per_100sp"] == "Measured"   # a gap note is not a proxy
    assert g["commit_activity_pct"] == "Absent"          # never upgraded
    assert g["attrition_rate_pct"] == "Proxy"            # other projects' notes are ignored; mapping already said proxy


def test_coverage_grid_on_real_data_flags_noted_proxies(runs):
    from rise.agents.processor import coverage_grid
    con = sqlite3.connect(runs["path"])
    g = coverage_grid(pd.read_sql("select * from metric_mapping", con), pd.read_sql("select * from data_notes", con)).set_index(["project_id", "metric_id"]).coverage
    assert len(g) == 100 and set(g) <= {"Measured", "Proxy", "Absent"}
    assert g[("P1", "schedule_variance_days")] == "Proxy"          # earned-schedule estimate, no milestone dates
    assert g[("P2", "escalation_score")] == "Proxy"                # text-mined from meeting notes
