"""Backend refresh: re-run the whole RISE pipeline on every project folder currently in Project_Data.

Used by the dashboard's Refresh button. It runs into a temporary store first, so a failed run never damages the data the
dashboard is showing; only a successful run replaces the live store."""
from __future__ import annotations
import os, shutil, tempfile, threading, time
from pathlib import Path

from .ingest import DB_PATH, LOAD_ERRORS

_LOCK = threading.Lock()


def live_db_path() -> Path:
    return Path(os.environ["RISE_DB"]) if os.environ.get("RISE_DB") else DB_PATH


def refresh(before_replace=None) -> dict:
    """Returns dict(ok, message, projects, seconds, warnings). `before_replace` is called just before the live store is replaced
    (the dashboard closes its open connection there; needed on Windows)."""
    if not _LOCK.acquire(blocking=False):
        return dict(ok=False, message="A refresh is already running. Try again in a minute.", projects=0, seconds=0.0, warnings=[])
    t0 = time.time()
    tmp_dir = Path(tempfile.mkdtemp(prefix="rise_refresh_"))
    try:
        from .pipeline import run                      # imported here so the dashboard starts fast
        tmp_db = tmp_dir / "rise.db"
        from .ingest import DEPLOY_DB
        live = live_db_path()
        res = run(db_path=tmp_db, verbose=False, history_from=live if live.exists() else DEPLOY_DB)   # keep the weekly history
        warnings = list(LOAD_ERRORS)
        if before_replace:
            before_replace()
        target = live_db_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(tmp_db, target)
        import sqlite3
        n = sqlite3.connect(target).execute("select count(*) from projects").fetchone()[0]
        return dict(ok=True, message=f"Analysis refreshed for {n} project(s).", projects=n, seconds=time.time() - t0, warnings=warnings)
    except SystemExit as e:
        return dict(ok=False, message=str(e), projects=0, seconds=time.time() - t0, warnings=list(LOAD_ERRORS))
    except Exception as e:
        return dict(ok=False, message=f"Refresh failed, the previous results are still shown. ({type(e).__name__}: {str(e)[:200]})", projects=0, seconds=time.time() - t0, warnings=list(LOAD_ERRORS))
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        _LOCK.release()


if __name__ == "__main__":
    r = refresh()
    print(r["message"], f"({r['seconds']:.0f}s)")
    for w in r["warnings"]:
        print("  !", w)
