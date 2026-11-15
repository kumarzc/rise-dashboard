"""Layers 1 and 2: ingest every project through its adapter and persist everything in RISE's internal SQLite store."""
from __future__ import annotations
import json, sqlite3
from pathlib import Path
import pandas as pd

from .schema import ROOT, load_catalog
from .common import load_config
from .adapters import run_adapter

DB_PATH = ROOT / "data" / "store" / "rise.db"
DEPLOY_DB = ROOT / "data" / "deploy" / "rise_app.db"   # slim copy shipped to hosts (no raw tables)


def connect(path: Path | None = None) -> sqlite3.Connection:
    p = Path(path or DB_PATH)
    p.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(p)


def file_catalog(project_id: str, folder: Path) -> pd.DataFrame:
    rows = []
    for f in sorted(Path(folder).rglob("*")):
        if f.is_file():
            rows.append(dict(project_id=project_id, file=f.relative_to(folder).as_posix(), type=f.suffix.lower().lstrip("."), kb=round(f.stat().st_size / 1024, 1)))
    return pd.DataFrame(rows)


LOAD_ERRORS: list[str] = []      # projects found in Project_Data that could not be loaded (shown after a refresh)


def load_bundles(only: list[str] | None = None):
    out = []
    LOAD_ERRORS.clear()
    for p in load_config():
        if only and p["id"] not in only:
            continue
        if p["path"] is None:
            msg = f"{p['id']} {p['name']}: data folder not found for pattern {p['folder']}"
            print("  ! " + msg); LOAD_ERRORS.append(msg)
            continue
        if not p.get("adapter"):
            msg = f"{p['name']} ({p['folder']}): folder layout not recognised, so it was skipped. Use the artifact-blueprint layout (00_Metadata, 01_Project, ...) or add an adapter."
            print("  ! " + msg); LOAD_ERRORS.append(msg)
            continue
        try:
            b = run_adapter(p["adapter"], p["id"], p["code"], p["name"], p["path"])
        except Exception as e:                      # one bad project must not stop the others
            msg = f"{p['id']} {p['name']}: could not be read ({type(e).__name__}: {str(e)[:140]})"
            print("  ! " + msg); LOAD_ERRORS.append(msg)
            continue
        b.master["folder"] = str(p["path"])
        out.append(b)
    if not out:
        raise SystemExit("RISE found none of the project data folders. Check that Project_Data sits in this folder or one level up, "
                         "and that the 'folder' patterns in config/projects.yaml match your folder names.")
    return out


def persist(bundles, con: sqlite3.Connection) -> None:
    """Write raw tables, file catalog, standardised sprint metrics, evidence and narrative docs.
    Every table is rebuilt except the weekly history (rise.weekly), which accumulates across runs."""
    cur = con.cursor()
    for (t,) in cur.execute("select name from sqlite_master where type='table'").fetchall():
        if t != "weekly_snapshots":
            cur.execute(f'drop table "{t}"')
    cat = []
    projects, sprints, ev, docs, srcs, notes = [], [], [], [], [], []
    for b in bundles:
        m = dict(b.master); m["thresholds"] = json.dumps(m.get("thresholds", {})); m["calibration"] = json.dumps(m.get("calibration", {}))
        projects.append(m)
        s = b.sprints.copy()
        for c in ("start", "end"):
            if c in s: s[c] = pd.to_datetime(s[c]).dt.strftime("%Y-%m-%d")
        sprints.append(s)
        for metric, df in b.evidence.items():
            d = df.copy().astype(object).where(df.notna(), None)
            for rec in d.to_dict("records"):
                ev.append(dict(project_id=b.project_id, metric_id=metric, sprint_id=str(rec.get("sprint_id") or rec.get("Sprint") or ""), record=json.dumps(rec, default=str)))
        docs += b.docs
        srcs += [dict(project_id=b.project_id, metric_id=k, source=v) for k, v in b.sources.items()]
        notes += [dict(project_id=b.project_id, note=n) for n in b.notes]
        for name, df in b.raw_tables.items():
            df.astype(str).to_sql(f"raw__{b.project_id}__{name}"[:60], con, index=False, if_exists="replace")
        cat.append(file_catalog(b.project_id, Path(b.master["folder"])))
    pd.DataFrame(projects).to_sql("projects", con, index=False)
    pd.concat(sprints).to_sql("sprint_metrics", con, index=False)
    pd.DataFrame(ev).to_sql("evidence", con, index=False)
    pd.DataFrame(docs).to_sql("docs", con, index=False)
    pd.DataFrame(srcs).to_sql("metric_sources", con, index=False)
    pd.DataFrame(notes).to_sql("data_notes", con, index=False)
    pd.concat(cat).to_sql("file_catalog", con, index=False)
    load_catalog().to_sql("metric_catalog", con, index=False)
    con.commit()
