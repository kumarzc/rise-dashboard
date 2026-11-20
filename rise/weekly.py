"""Weekly history: one snapshot row per project per ISO calendar week (Monday to Sunday).

Every pipeline run replaces the rows of the current ISO week and never touches other weeks. Week-on-week change is this week's
health minus the health of the immediately preceding ISO week; it stays blank (NaN) when that week has no snapshot."""
from __future__ import annotations
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd

TABLE = "weekly_snapshots"
COLS = ["iso_year", "iso_week", "run_timestamp", "project_id", "health_score", "health_rag", "risk_pct", "milestone_risk",
        "milestone_slip_days", "coverage", "sprint_no", "sprint_id"]
THIN_COVERAGE = 0.5


def iso_week(ts: datetime) -> tuple[int, int]:
    y, w, _ = ts.isocalendar()
    return int(y), int(w)


def previous_iso_week(year: int, week: int) -> tuple[int, int]:
    monday = datetime.fromisocalendar(year, week, 1)
    return iso_week(monday - timedelta(days=7))


def milestone_band(slip_days: float, target: float, critical: float) -> str:
    """Milestone risk from the latest schedule variance and the project's own thresholds for it:
    Low at or inside target, High beyond critical, Medium in between. n/a when the project has no schedule variance."""
    if slip_days is None or pd.isna(slip_days):
        return "n/a"
    return "Low" if slip_days <= target else "High" if slip_days > critical else "Medium"


def thin_data_note(coverage: float) -> str | None:
    if coverage is None or pd.isna(coverage) or coverage >= THIN_COVERAGE:
        return None
    return f"Thin data: {coverage * 100:.0f}% coverage. Missing fields lower the score; nothing is filled in."


def has_table(con: sqlite3.Connection, name: str = TABLE) -> bool:
    return con.execute("select 1 from sqlite_master where type='table' and name=?", (name,)).fetchone() is not None


def _create(con: sqlite3.Connection) -> None:
    con.execute(f'create table if not exists {TABLE} (iso_year integer, iso_week integer, run_timestamp text, project_id text, health_score real, '
                'health_rag text, risk_pct real, milestone_risk text, milestone_slip_days real, coverage real, sprint_no integer, sprint_id text)')


def seed_history(con: sqlite3.Connection, source: Path | None) -> int:
    """If `con` has no history yet, copy it from another RISE database (the committed deploy copy, or the live store during a refresh)."""
    if has_table(con) or source is None or not Path(source).exists():
        return 0
    src = sqlite3.connect(source)
    try:
        if not has_table(src):
            return 0
        df = pd.read_sql(f"select * from {TABLE}", src)
    finally:
        src.close()
    _create(con)
    df = df.reindex(columns=COLS)
    con.executemany(f'insert into {TABLE} values ({",".join("?" * len(COLS))})', df.astype(object).where(df.notna(), None).values.tolist())
    con.commit()
    return len(df)


def write_snapshot(con: sqlite3.Connection, rows: pd.DataFrame, now: datetime) -> tuple[int, int]:
    """rows: one row per project with health_score, health_rag, risk_pct, milestone_risk, milestone_slip_days, coverage, sprint_no, sprint_id.
    Replaces this ISO week's rows only. Returns (iso_year, iso_week)."""
    y, w = iso_week(now)
    _create(con)
    con.execute(f"delete from {TABLE} where iso_year=? and iso_week=?", (y, w))
    df = rows.assign(iso_year=y, iso_week=w, run_timestamp=now.isoformat(timespec="seconds")).reindex(columns=COLS)
    con.executemany(f'insert into {TABLE} values ({",".join("?" * len(COLS))})', df.astype(object).where(df.notna(), None).values.tolist())
    con.commit()
    return y, w


def load_history(con: sqlite3.Connection) -> pd.DataFrame:
    if not has_table(con):
        return pd.DataFrame(columns=COLS)
    return pd.read_sql(f"select * from {TABLE} order by iso_year, iso_week, project_id", con)


def with_week_on_week(hist: pd.DataFrame) -> pd.DataFrame:
    """Adds wow_change = health minus the same project's health in the immediately preceding ISO week (NaN if there is none)."""
    h = hist.copy()
    if h.empty:
        return h.assign(wow_change=pd.Series(dtype=float))
    prev = h.apply(lambda r: previous_iso_week(int(r.iso_year), int(r.iso_week)), axis=1)
    h["_py"], h["_pw"] = [p[0] for p in prev], [p[1] for p in prev]
    base = h[["iso_year", "iso_week", "project_id", "health_score"]].rename(columns={"iso_year": "_py", "iso_week": "_pw", "health_score": "_prev_health"})
    h = h.merge(base, on=["_py", "_pw", "project_id"], how="left")
    h["wow_change"] = h.health_score - h._prev_health
    return h.drop(columns=["_py", "_pw", "_prev_health"])


def latest_week(hist: pd.DataFrame) -> pd.DataFrame:
    """Rows of the most recent ISO week in the history, with week-on-week change."""
    h = with_week_on_week(hist)
    if h.empty:
        return h
    y, w = h.sort_values(["iso_year", "iso_week"]).iloc[-1][["iso_year", "iso_week"]]
    return h[(h.iso_year == y) & (h.iso_week == w)].reset_index(drop=True)


def fmt_change(v: float) -> str:
    """'+4.2 ▲', '-3.1 ▼', '0.0 ●'; blank when there is no previous week."""
    if v is None or pd.isna(v):
        return ""
    v = round(float(v), 1)
    return f"+{v:.1f} ▲" if v > 0 else f"{v:.1f} ▼" if v < 0 else "0.0 ●"


def change_word(v: float) -> str:
    if v is None or pd.isna(v):
        return ""
    v = round(float(v), 1)
    return "up" if v > 0 else "down" if v < 0 else "no change"


def fmt_milestone(band: str, slip_days: float) -> str:
    if not band or band == "n/a" or slip_days is None or pd.isna(slip_days):
        return "n/a"
    return f"{band} · {slip_days:.0f} days slip"


def status_label(status: str | None) -> str:
    """Short status for the executive table, read from the project master's status text.
    'Closed: ...' -> Closed, 'Completed ...' -> Completed, 'In flight ...' / 'In progress ...' -> In progress; anything else is shown as given."""
    if status is None or pd.isna(status) or not str(status).strip():
        return "Unknown"
    t = str(status).strip()
    low = t.lower()
    if low.startswith("closed"):
        return "Closed"
    if low.startswith("completed"):
        return "Completed"
    if low.startswith("in flight") or low.startswith("in progress"):
        return "In progress"
    return t.split(":")[0].split("(")[0].strip() or "Unknown"


def is_closed_status(label: str) -> bool:
    """A closed or completed project has no next sprint, so a next-sprint Red forecast does not apply."""
    return label in ("Closed", "Completed")


def milestone_floor(risk_band: str, milestone_risk: str) -> tuple[str, bool]:
    """Display-only floor: a High milestone slip is never shown as Low next-sprint risk.
    Returns (band to display, whether the floor was applied). The model's own number is not changed."""
    if milestone_risk == "High" and risk_band == "Low":
        return "Medium", True
    return risk_band, False


def executive_table(con: sqlite3.Connection) -> pd.DataFrame:
    """One row per project for the latest ISO week in the history: the executive summary (dashboard page and weekly email)."""
    cur = latest_week(load_history(con))
    if cur.empty:
        return cur
    pr = pd.read_sql("select project_id, name, status, planned_sprints from projects", con) if has_table(con, "projects") \
        else pd.DataFrame(columns=["project_id", "name", "status", "planned_sprints"])
    cur = cur.merge(pr, on="project_id", how="left")
    cur["name"] = cur["name"].fillna(cur.project_id)
    cur["status_label"] = cur.status.map(status_label)
    cur["is_closed"] = cur.status_label.map(is_closed_status)
    cur["risk_band_display"] = [milestone_floor(risk_word(r), m)[0] if not c else "n/a"
                                for r, m, c in zip(cur.risk_pct, cur.milestone_risk, cur.is_closed)]
    cur["risk_floor_applied"] = [milestone_floor(risk_word(r), m)[1] and not c
                                 for r, m, c in zip(cur.risk_pct, cur.milestone_risk, cur.is_closed)]
    cur["change_text"] = cur.wow_change.map(fmt_change)
    cur["change_word"] = cur.wow_change.map(change_word)
    cur["milestone_text"] = [fmt_milestone(b, d) for b, d in zip(cur.milestone_risk, cur.milestone_slip_days)]
    cur["thin_note"] = cur.coverage.map(thin_data_note)
    return cur.sort_values("project_id").reset_index(drop=True)


def risk_word(risk_pct: float) -> str:
    """Next-sprint Red band in words (same cut-offs as the risk meter: 15% and 35%)."""
    if risk_pct is None or pd.isna(risk_pct):
        return "n/a"
    return "Low" if risk_pct < 15 else "Medium" if risk_pct < 35 else "High"
