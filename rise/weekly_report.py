"""Weekly RISE email: executive summary of every project with links to the hosted dashboard for deep dives.

    python -m rise.weekly_report

Always writes the HTML to outbox/weekly/<YYYY-MM-DD>.html. Sends it only when all of RISE_SMTP_HOST, RISE_SMTP_PORT, RISE_SMTP_USER,
RISE_SMTP_PASSWORD and RISE_SMTP_FROM are set (smtplib with STARTTLS); recipients and the dashboard link come from config/recipients.yaml.
The SMTP password is read from the environment only and is never written anywhere."""
from __future__ import annotations
import os, smtplib, sqlite3
from datetime import date
from email.message import EmailMessage
from html import escape
from pathlib import Path
from urllib.parse import urlencode
import pandas as pd
import yaml

from .schema import CONFIG, ROOT, GREEN_MIN, AMBER_MIN
from .ingest import DB_PATH, DEPLOY_DB
from . import weekly

SMTP_VARS = ["RISE_SMTP_HOST", "RISE_SMTP_PORT", "RISE_SMTP_USER", "RISE_SMTP_PASSWORD", "RISE_SMTP_FROM"]
OUTBOX = ROOT / "outbox" / "weekly"
RAGC = {"Green": "#1e9e5a", "Amber": "#f2a900", "Red": "#e03e3e", "n/a": "#9aa5b1"}
RAGFG = {"Green": "#ffffff", "Amber": "#3b2a00", "Red": "#ffffff", "n/a": "#ffffff"}


def subject(day: date) -> str:
    return f"RISE - Weekly Project Health Dashboard {day:%Y-%m-%d}"


def load_config(path: Path | None = None) -> dict:
    cfg = yaml.safe_load(open(path or CONFIG / "recipients.yaml", encoding="utf-8")) or {}
    if not cfg.get("recipients") or not cfg.get("dashboard_url"):
        raise SystemExit("config/recipients.yaml needs a 'dashboard_url' and a non-empty 'recipients' list.")
    return cfg


def deep_link(base: str, pid: str) -> str:
    return base.rstrip("/") + "/?" + urlencode({"page": "Project", "pid": pid})


def _num(v, unit="", nd=0):
    return "n/a" if v is None or pd.isna(v) else f"{v:.{nd}f}{unit}"


def build_html(table: pd.DataFrame, dashboard_url: str, day: date) -> str:
    title = escape(subject(day))
    td = 'style="padding:8px 10px;border-bottom:1px solid #eef1f5;vertical-align:top"'
    th = 'style="text-align:left;padding:8px 10px;border-bottom:2px solid #e3e8ef;background:#fafbfc;color:#5b6b7f;font-size:12px;text-transform:uppercase"'
    rows = []
    for _, r in table.iterrows():
        rag = r.health_rag if r.health_rag in RAGC else "n/a"
        chip = f'<span style="background:{RAGC[rag]};color:{RAGFG[rag]};padding:2px 9px;border-radius:999px;font-weight:600;font-size:12px">{escape(rag)}</span>'
        change = f"{escape(r.change_text)} ({escape(r.change_word)})" if r.change_text else "n/a (no previous week)"
        thin = f'<div style="color:#8a5a00;font-size:12px;margin-top:4px">{escape(r.thin_note)}</div>' if r.thin_note else ""
        rows.append(f"<tr><td {td}><b>{escape(str(r['name']))}</b> ({escape(r.project_id)}){thin}</td><td {td}>{_num(r.health_score)}</td><td {td}>{chip}</td>"
                    f"<td {td}>{change}</td><td {td}>{_num(r.risk_pct, '%')} ({weekly.risk_word(r.risk_pct)})</td><td {td}>{escape(r.milestone_text)}</td><td {td}>{_num(r.coverage * 100 if pd.notna(r.coverage) else None, '%')}</td>"
                    f'<td {td}><a href="{escape(deep_link(dashboard_url, r.project_id))}">Open {escape(str(r["name"]))}</a></td></tr>')
    heads = "".join(f"<th {th}>{h}</th>" for h in ("Project", "Health", "RAG", "Week-on-week change", "Next-sprint Red", "Milestone risk", "Coverage", "Deep dive"))
    week = f"ISO week {int(table.iso_year.iloc[0])}-W{int(table.iso_week.iloc[0]):02d}" if len(table) else "no snapshot yet"
    body = "".join(rows) or f'<tr><td {td} colspan="8">No weekly snapshot is stored yet. Run python -m rise.pipeline first.</td></tr>'
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title></head>
<body style="font-family:Segoe UI,Arial,sans-serif;color:#14213d;background:#f5f7fa;margin:0;padding:24px">
<div style="max-width:1000px;margin:auto;background:#fff;border:1px solid #e3e8ef;border-radius:12px;padding:24px">
<h1 style="font-size:22px;margin:0 0 4px 0">{title}</h1>
<div style="color:#5b6b7f;margin-bottom:16px">{escape(week)} · {len(table)} project(s)</div>
<h2 style="font-size:16px">How RISE scores</h2>
<p style="font-size:14px;line-height:1.5">RISE reads each project's own data across five dimensions (Project, Development, Quality, Resource, Communication) and scores 20 metrics against their thresholds into a 0-100 health score.
Next-sprint Red is the probability that the next sprint is assessed Red, from a model validated leave-one-project-out (it never saw the project it scores); treat it as directional.
Milestone risk comes from the latest schedule variance against the project's own thresholds. Coverage is the share of the 20 metrics the project's data can supply; missing metrics are left blank, never filled in.</p>
<h2 style="font-size:16px">Executive summary</h2>
<table style="width:100%;border-collapse:collapse;font-size:14px"><tr>{heads}</tr>{body}</table>
<h2 style="font-size:16px">RAG bands</h2>
<p style="font-size:14px">Green: {GREEN_MIN} and above. Amber: {AMBER_MIN} to {GREEN_MIN}. Red: below {AMBER_MIN}. Next-sprint Red: below 15% low, 15-35% medium, 35% and above high.</p>
<h2 style="font-size:16px">Week-on-week change</h2>
<p style="font-size:14px;line-height:1.5">The change is this week's health score minus last week's (ISO weeks, Monday to Sunday). It is n/a when there is no snapshot for the previous week.
It shows how the score moved, not why: RISE does not record which actions were taken, so a change must not be read as the effect of an action.</p>
<p style="font-size:14px">Full dashboard: <a href="{escape(dashboard_url)}">{escape(dashboard_url)}</a></p>
</div></body></html>"""


def smtp_settings() -> dict | None:
    vals = {k: os.environ.get(k) for k in SMTP_VARS}
    return vals if all(vals.values()) else None


def send(html: str, subj: str, recipients: list[str], cfg: dict) -> None:
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = subj, cfg["RISE_SMTP_FROM"], ", ".join(recipients)
    msg.set_content("This email needs an HTML-capable mail client.")
    msg.add_alternative(html, subtype="html")
    with smtplib.SMTP(cfg["RISE_SMTP_HOST"], int(cfg["RISE_SMTP_PORT"]), timeout=30) as s:
        s.starttls()
        s.login(cfg["RISE_SMTP_USER"], cfg["RISE_SMTP_PASSWORD"])
        s.send_message(msg)


def main(db_path: Path | None = None, day: date | None = None, outbox: Path | None = None, config_path: Path | None = None) -> dict:
    day = day or date.today()
    cfg = load_config(config_path)
    path = Path(db_path) if db_path else (DB_PATH if DB_PATH.exists() else DEPLOY_DB)
    con = sqlite3.connect(path)
    try:
        table = weekly.executive_table(con)
    finally:
        con.close()
    html = build_html(table, cfg["dashboard_url"], day)
    out_dir = Path(outbox or OUTBOX)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{day:%Y-%m-%d}.html"
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out}")
    smtp = smtp_settings()
    if smtp is None:
        print("Email not sent: SMTP settings missing")
        return dict(sent=False, path=out, subject=subject(day))
    send(html, subject(day), cfg["recipients"], smtp)
    print(f"Email sent to {len(cfg['recipients'])} recipient(s): {subject(day)}")
    return dict(sent=True, path=out, subject=subject(day))


if __name__ == "__main__":
    main()
