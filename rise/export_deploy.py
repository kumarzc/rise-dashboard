"""Write a slim, deployable copy of the results database (no raw project tables) to data/deploy/rise_app.db.

    python -m rise.pipeline && python -m rise.export_deploy
The dashboard reads data/store/rise.db when it exists, otherwise this file, so a host only needs the slim copy."""
import sqlite3
from pathlib import Path
from .ingest import DB_PATH, DEPLOY_DB


def main():
    if not DB_PATH.exists():
        raise SystemExit("Run `python -m rise.pipeline` first.")
    DEPLOY_DB.parent.mkdir(parents=True, exist_ok=True)
    if DEPLOY_DB.exists():
        DEPLOY_DB.unlink()
    src = sqlite3.connect(DB_PATH)
    dst = sqlite3.connect(DEPLOY_DB)
    keep = [r[0] for r in src.execute("select name from sqlite_master where type='table'") if not r[0].startswith("raw__")]
    for t in keep:
        sql = src.execute("select sql from sqlite_master where name=?", (t,)).fetchone()[0]
        dst.execute(sql)
        cols = [c[1] for c in src.execute(f'pragma table_info("{t}")')]
        rows = src.execute(f'select * from "{t}"').fetchall()
        dst.executemany(f'insert into "{t}" values ({",".join("?" * len(cols))})', rows)
    dst.commit(); dst.execute("vacuum"); dst.close(); src.close()
    print(f"Wrote {DEPLOY_DB} ({DEPLOY_DB.stat().st_size / 1e6:.1f} MB, {len(keep)} tables, raw tables excluded)")


if __name__ == "__main__":
    main()
