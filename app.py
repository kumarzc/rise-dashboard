"""RISE - Risk Intelligence Signal Engine. Dashboard (synthesis and output layer).   Run:  streamlit run app.py

Drill-down: Portfolio matrix -> Project (dimensions and every metric) -> Dimension (issues, reasons, fixes) -> Metric (why it is Green, Amber or Red, with evidence)."""
from __future__ import annotations
import html, json, os, sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from rise.schema import DIMENSIONS, GREEN_MIN, AMBER_MIN, rag_from_score
from rise.ingest import DB_PATH, DEPLOY_DB
from rise.knowledge import KnowledgeBase
from rise import weekly
from rise.agents.recommender import TERM_TO_HORIZON
from rise.agents.processor import coverage_grid

st.set_page_config(page_title="RISE | Risk Intelligence Signal Engine", page_icon="◈", layout="wide", initial_sidebar_state="expanded")

RAGC = {"Green": "#1e9e5a", "Amber": "#f2a900", "Red": "#e03e3e", "n/a": "#9aa5b1"}
RAGBG = {"Green": "#e3f5ea", "Amber": "#fdf3d8", "Red": "#fce4e4", "n/a": "#eef1f4"}
RISKRAG = lambda r: "Green" if r < 15 else "Amber" if r < 35 else "Red"
SEV = {"Critical": "#b42323", "High": "#e03e3e", "Medium": "#f2a900"}
FIXC = {"Coding & engineering": "#2f6fdb", "Resource change": "#7a4fd1", "QA cycle & testing": "#0f8f8f", "Process & planning": "#4a6280", "Scope & change control": "#b5651d",
        "Stakeholder & communication": "#c2417a", "Tooling & automation": "#2b7f4f", "Governance & escalation": "#8a5a00", "Training & skills": "#5b6bd6", "Budget & finance": "#9b3d3d"}
DIMDESC = {"Project": "Schedule, scope, budget and delivery pace", "Development": "Engineering activity and code health", "Quality": "Defects, leakage and test coverage",
           "Resource": "Utilisation, attrition, skills and availability", "Communication": "Escalations, complaints and collaboration"}

st.markdown("""<style>
html, body, [class*="css"] {font-family: "Segoe UI", -apple-system, Roboto, Helvetica, Arial, sans-serif;}
.block-container {padding-top: 1.2rem; padding-bottom: 3rem; max-width: 1400px;}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stSidebar"] {background: #0f1f3d;}
[data-testid="stSidebar"] * {color: #dbe4f3;}
[data-testid="stSidebar"] .stButton button {background: transparent; border: 0; color: #dbe4f3; text-align: left; justify-content: flex-start; padding: .55rem .8rem; border-radius: 8px; width: 100%; font-weight: 500;}
[data-testid="stSidebar"] .stButton button:hover {background: rgba(255,255,255,.09); color: #fff;}
[data-testid="stSidebar"] .stButton button[kind="primary"] {background: #0b6bcb; color: #fff;}
.brand {display:flex; align-items:center; gap:.6rem; padding:.3rem .4rem 1rem .4rem;}
.brand .mark {width:34px; height:34px; border-radius:9px; background:#0b6bcb; color:#fff; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:1.1rem;}
.brand .t1 {font-weight:700; color:#fff !important; font-size:1.15rem; line-height:1.05;}
.brand .t2 {font-size:.68rem; letter-spacing:.04em; opacity:.75; text-transform:uppercase;}
h1, h2, h3 {color:#14213d; letter-spacing:-.01em;}
.page-title {font-size:1.7rem; font-weight:700; color:#14213d; margin:.1rem 0 0 0;}
.page-sub {color:#5b6b7f; margin-bottom:1rem; font-size:.95rem;}
.crumb {color:#5b6b7f; font-size:.85rem; margin-bottom:.2rem;}
[data-testid="stVerticalBlockBorderWrapper"] {background:#fff; border-radius:12px; border:1px solid #e3e8ef !important; box-shadow:0 1px 2px rgba(16,24,40,.05);}
.kpi {background:#fff; border:1px solid #e3e8ef; border-radius:12px; padding:14px 18px; box-shadow:0 1px 2px rgba(16,24,40,.05);}
.kpi .v {font-size:1.9rem; font-weight:700; color:#14213d; line-height:1.1;}
.kpi .l {color:#5b6b7f; font-size:.8rem; text-transform:uppercase; letter-spacing:.04em;}
.chip {display:inline-block; padding:2px 10px; border-radius:999px; font-size:.74rem; font-weight:600; margin-right:4px; white-space:nowrap;}
.dot {display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:6px; vertical-align:middle;}
.muted {color:#5b6b7f; font-size:.85rem;}
.small {font-size:.82rem;}
.pname {font-weight:700; font-size:1.05rem; color:#14213d;}
.xh {font-weight:600; color:#5b6b7f; font-size:.72rem; text-transform:uppercase; letter-spacing:.04em;}
.num {font-weight:600; color:#14213d; font-variant-numeric:tabular-nums; margin-left:2px;}
.st-key-extable [data-testid="stHorizontalBlock"] {padding:.55rem .4rem; border-bottom:1px solid #eef1f5; gap:.6rem;}
.st-key-extable [data-testid="stHorizontalBlock"]:first-of-type {background:#fafbfc; border-bottom:2px solid #e3e8ef; border-radius:8px 8px 0 0;}
.st-key-extable [data-testid="stHorizontalBlock"]:hover {background:#f7f9fc;}
.st-key-extable [data-testid="stMarkdownContainer"] p {margin:0;}
.st-key-extable .stButton button {padding:.2rem .6rem; min-height:0;}
[data-testid="stDataFrame"] {border:1px solid #e3e8ef; border-radius:8px;}
table.t {width:100%; border-collapse:collapse; font-size:.9rem;}
table.t th {text-align:left; font-weight:600; color:#5b6b7f; font-size:.74rem; text-transform:uppercase; letter-spacing:.04em; padding:8px 10px; border-bottom:2px solid #e3e8ef; background:#fafbfc;}
table.t td {padding:9px 10px; border-bottom:1px solid #eef1f5; vertical-align:middle;}
table.t tr.dimrow td {background:#f3f6fb; font-weight:600; color:#14213d;}
.bar {height:8px; border-radius:6px; background:#e9edf3; overflow:hidden; min-width:90px;}
.bar > div {height:100%; border-radius:6px;}
.flow {display:flex; gap:8px; flex-wrap:wrap; margin:.4rem 0 1rem 0;}
.step {flex:1; min-width:190px; border:1px solid #e3e8ef; border-radius:10px; padding:10px 12px; background:#fff; border-top:4px solid #9aa5b1;}
.step .n {font-size:.72rem; color:#5b6b7f; text-transform:uppercase; letter-spacing:.04em;}
.step .a {font-weight:700; color:#14213d;}
.banner {border-left:5px solid; border-radius:8px; padding:10px 14px; margin:.4rem 0;}
.legend span {margin-right:14px; font-size:.82rem; color:#33415c;}
.stButton button[kind="primary"] {background:#0b6bcb; border:0; border-radius:8px; font-weight:600;}
.stButton button[kind="secondary"] {border-radius:8px;}
</style>""", unsafe_allow_html=True)


# ------------------------------------------------------------------ optional password gate (set RISE_PASSWORD on the host)
if os.environ.get("RISE_PASSWORD") and not st.session_state.get("ok"):
    st.markdown('<div class="page-title">RISE</div><div class="page-sub">Risk Intelligence Signal Engine</div>', unsafe_allow_html=True)
    pw = st.text_input("Password", type="password")
    if pw and pw == os.environ["RISE_PASSWORD"]:
        st.session_state["ok"] = True; st.rerun()
    elif pw:
        st.error("Incorrect password")
    st.stop()


# ------------------------------------------------------------------ data
@st.cache_resource
def con():
    path = Path(os.environ["RISE_DB"]) if os.environ.get("RISE_DB") else (DB_PATH if DB_PATH.exists() else DEPLOY_DB)
    if not path.exists():
        st.error("No data store yet. Run:  python -m rise.pipeline"); st.stop()
    return sqlite3.connect(path, check_same_thread=False)


@st.cache_data
def q(sql: str) -> pd.DataFrame:
    return pd.read_sql(sql, con())


def need(*tables):
    have = set(q("select name from sqlite_master where type='table'").name)
    if not set(tables) <= have:
        st.error("The data store is from an older version. Run:  python -m rise.pipeline"); st.stop()


need("scorecard", "metric_state", "recommendations", "validation_status", "agent_runs", "metric_mapping")
SC, MS, RC = q("select * from scorecard"), q("select * from metric_state"), q("select * from recommendations")
PR, VS, VF = q("select * from projects"), q("select * from validation_status"), q("select * from validation_findings")
names = dict(zip(PR.project_id, PR.name))
codes = dict(zip(PR.project_id, PR.code))
full = dict(zip(PR.project_id, PR.project_name))
for c in ("measured", "worsening", "is_issue"):
    MS[c] = MS[c].astype(bool)


# ------------------------------------------------------------------ small UI helpers
def chip(text, color="#4a6280", bg=None, fg="#fff"):
    style = f"background:{bg or color}; color:{fg if not bg else color};"
    return f'<span class="chip" style="{style}">{text}</span>'


def rag_chip(rag):
    return chip(rag, RAGC.get(rag, "#888"))


def horizon_chip(a):
    """Action horizon chip: explicit playbook horizon, else Short term -> Before release, Long term -> After release."""
    h = a.get("horizon") or TERM_TO_HORIZON[a["term"]]
    return chip(h, "#33415c", bg="#eef1f6")


def health_gauge(value, height=200, title=None, number_size=38):
    rag = rag_from_score(value) if pd.notna(value) else "n/a"
    f = go.Figure(go.Indicator(mode="gauge+number", value=None if pd.isna(value) else float(value), number={"valueformat": ".0f", "font": {"size": number_size, "color": "#14213d"}},
                               title={"text": title or "", "font": {"size": 13, "color": "#5b6b7f"}},
                               gauge={"axis": {"range": [0, 100], "tickvals": [0, AMBER_MIN, GREEN_MIN, 100], "tickfont": {"size": 10}, "tickmode": "array", "ticktext": ["0", "70", "90", "100"]}, "bar": {"color": RAGC[rag], "thickness": 0.28},
                                      "bgcolor": "white", "borderwidth": 0,
                                      "steps": [{"range": [0, AMBER_MIN], "color": RAGBG["Red"]}, {"range": [AMBER_MIN, GREEN_MIN], "color": RAGBG["Amber"]}, {"range": [GREEN_MIN, 100], "color": RAGBG["Green"]}]}))
    f.update_layout(height=height, margin=dict(l=30, r=34, t=34 if title else 12, b=0), paper_bgcolor="rgba(0,0,0,0)", font={"family": "Segoe UI, Arial"})
    return f


def risk_gauge(value, height=200, title="Next-sprint Red risk"):
    rag = RISKRAG(value)
    f = go.Figure(go.Indicator(mode="gauge+number", value=float(value), number={"valueformat": ".0f", "suffix": "%", "font": {"size": 34, "color": "#14213d"}},
                               title={"text": title, "font": {"size": 13, "color": "#5b6b7f"}},
                               gauge={"axis": {"range": [0, 100], "tickvals": [0, 15, 35, 100], "tickfont": {"size": 10}, "tickmode": "array", "ticktext": ["0", "70", "90", "100"]}, "bar": {"color": RAGC[rag], "thickness": 0.28}, "bgcolor": "white", "borderwidth": 0,
                                      "steps": [{"range": [0, 15], "color": RAGBG["Green"]}, {"range": [15, 35], "color": RAGBG["Amber"]}, {"range": [35, 100], "color": RAGBG["Red"]}]}))
    f.update_layout(height=height, margin=dict(l=18, r=18, t=34, b=0), paper_bgcolor="rgba(0,0,0,0)")
    return f


def plot(fig, key=None):
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key=key)


def fmt(v, unit=""):
    if pd.isna(v):
        return "n/a"
    return (f"{v:,.1f} {unit}" if abs(v) < 1000 else f"{v:,.0f} {unit}").strip()


def bar(score):
    rag = rag_from_score(score) if pd.notna(score) else "n/a"
    w = 0 if pd.isna(score) else max(2, min(100, score))
    return f'<div class="bar"><div style="width:{w}%; background:{RAGC[rag]}"></div></div>'


COLWORDS = {"id": "ID", "pct": "%", "inr": "(INR)", "kloc": "KLOC", "min": "(min)", "rag": "RAG", "qa": "QA", "uat": "UAT", "sla": "SLA", "kpi": "KPI"}


def nice_col(c):
    """snake_case record keys -> plain column labels (sprint_id -> Sprint, coverage_pct -> Coverage %)."""
    c = str(c)
    if c == "sprint_id":
        return "Sprint"
    if c == "kb":
        return "Size (KB)"
    txt = " ".join(COLWORDS.get(w.lower(), w) for w in c.replace("-", "_").split("_") if w)
    return txt[:1].upper() + txt[1:]


def show_table(df, height=None, max_height=480, drop=("project_id",), labels=None):
    """One look for every data table: plain headers, dates without midnight times, numbers rounded, no index, height fitted to the rows."""
    if df is None or len(df) == 0:
        st.caption("No rows to show."); return
    d = df.drop(columns=[c for c in drop if c in df.columns]).copy()
    cfg = {}
    for c in d.columns:
        if d[c].dtype == object:
            num = pd.to_numeric(d[c], errors="coerce")
            if num.notna().sum() and num.notna().sum() == d[c].notna().sum():
                d[c] = num
            else:
                d[c] = d[c].map(lambda v: v[:-9] if isinstance(v, str) and v.endswith(" 00:00:00") else v)
        if pd.api.types.is_float_dtype(d[c]):
            vals = d[c].dropna()
            whole = len(vals) > 0 and bool((vals == vals.round()).all())
            cfg[c] = st.column_config.NumberColumn(format="%d" if whole else "%.1f")
    names_ = {c: (labels or {}).get(c, nice_col(c)) for c in d.columns}
    cfg = {names_[c]: v for c, v in cfg.items()}
    d = d.rename(columns=names_)
    st.dataframe(d, hide_index=True, use_container_width=True, height=height or min(max_height, 38 + 35 * len(d)), column_config=cfg)


def go_to(page, pid=None, dim=None, mid=None):
    st.session_state["page"] = page
    if pid is not None:
        st.session_state["pid"] = pid
    st.session_state["dim"] = dim
    st.session_state["mid"] = mid


def nav_button(label, page, pid=None, dim=None, key=None, primary=False):
    st.button(label, key=key, on_click=go_to, args=(page, pid, dim), type="primary" if primary else "secondary", use_container_width=True)


def latest_row(pid):
    d = SC[SC.project_id == pid].sort_values("sprint_no")
    return d.iloc[-1] if len(d) else None


def validator_banner(pid):
    v = VS[VS.project_id == pid].iloc[0]
    color = {"Passed": RAGC["Green"], "Passed with gaps": RAGC["Amber"], "Failed": RAGC["Red"]}[v.status]
    f = VF[(VF.project_id == pid) & (VF.severity != "info")]
    body = v.summary
    st.markdown(f'<div class="banner" style="border-color:{color}; background:{color}14"><b>Validator Agent: {v.status}</b><br><span class="small">{body}</span></div>', unsafe_allow_html=True)
    if v.status == "Failed":
        for _, r in f.iterrows():
            st.markdown(f"- **Information missing** ({r.area}): {r.message} *Needed:* {r.action}")


# ------------------------------------------------------------------ sidebar navigation
if "page" not in st.session_state:
    st.session_state.update(page="Executive", pid=PR.project_id.iloc[0], dim=None, mid=None)
    _qp = st.query_params            # deep links from the weekly email: ?page=Project&pid=P4
    if _qp.get("pid") in set(PR.project_id):
        st.session_state["pid"] = _qp["pid"]
        st.session_state["page"] = _qp.get("page") if _qp.get("page") in ("Project", "Trends", "Data") else "Project"
with st.sidebar:
    st.markdown('<div class="brand"><div class="mark">R</div><div><div class="t1">RISE</div><div class="t2">Risk Intelligence Signal Engine</div></div></div>', unsafe_allow_html=True)
    cur = st.session_state["page"]
    for label, page in (("Executive summary", "Executive"), ("Portfolio", "Portfolio"), ("Project drill-down", "Project"), ("Action plan", "Actions"), ("Trends", "Trends"),
                        ("Agent pipeline", "Agents"), ("Model & validation", "Model"), ("Data & coverage", "Data")):
        active = cur == page or (page == "Project" and cur in ("Dimension", "Metric"))
        st.button(label, key=f"nav_{page}", on_click=go_to, args=(page,), type="primary" if active else "secondary", use_container_width=True)
    st.markdown("---")
    if cur not in ("Executive", "Portfolio", "Actions", "Model"):
        st.selectbox("Project", PR.project_id, key="pid", format_func=lambda p: f"{names[p]} ({p})")
    try:
        _p = Path(os.environ["RISE_DB"]) if os.environ.get("RISE_DB") else (DB_PATH if DB_PATH.exists() else DEPLOY_DB)
        from datetime import datetime
        st.markdown(f'<div class="small" style="opacity:.8">Data as of {datetime.fromtimestamp(_p.stat().st_mtime):%d %b %Y, %H:%M}<br>{len(PR)} project(s) loaded</div>', unsafe_allow_html=True)
    except Exception:
        pass
    st.markdown('<div class="small" style="opacity:.7">RAG: Green 90+, Amber 70-90, Red below 70. Risk meter: next-sprint Red probability.</div>', unsafe_allow_html=True)


def sprint_picker(pid):
    d = SC[SC.project_id == pid].sort_values("sprint_no")
    ids = d.sprint_no.tolist()
    key = f"sp_{pid}"
    if key not in st.session_state or st.session_state[key] not in ids:
        st.session_state[key] = ids[-1]
    n = st.select_slider("As of sprint", options=ids, key=key, format_func=lambda x: d[d.sprint_no == x].sprint_id.iloc[0])
    return d[d.sprint_no == n].iloc[0]


def legend():
    st.markdown('<div class="legend"><span><span class="dot" style="background:#1e9e5a"></span>Green: 90 and above</span><span><span class="dot" style="background:#f2a900"></span>Amber: 70 to 90</span>'
                '<span><span class="dot" style="background:#e03e3e"></span>Red: below 70</span></div>', unsafe_allow_html=True)


# ================================================================== helpers: coloured clickable cells
CELLCSS: list[str] = []
RAGFG = {"Green": "#ffffff", "Amber": "#3b2a00", "Red": "#ffffff", "n/a": "#ffffff"}


def paint(key, rag, round_=False):
    """Colour the Streamlit button with this key by RAG (so every score cell is a clickable, coloured control)."""
    c = RAGC.get(rag, "#9aa5b1")
    rad = "999px" if round_ else "8px"
    CELLCSS.append(f".st-key-{key} button {{background:{c} !important; color:{RAGFG.get(rag, '#fff')} !important; border:0 !important; font-weight:700 !important; border-radius:{rad} !important; "
                   f"justify-content:center !important; min-height:2.3rem;}} .st-key-{key} button:hover {{filter:brightness(.92); box-shadow:0 2px 6px rgba(0,0,0,.25);}}")


def flush_css():
    if CELLCSS:
        st.markdown("<style>" + "\n".join(CELLCSS) + "</style>", unsafe_allow_html=True)


def score_button(label, key, rag, page, pid, dim=None, mid=None, round_=False):
    paint(key, rag, round_)
    st.button(label, key=key, on_click=go_to, args=(page, pid, dim, mid), use_container_width=True)


DIRSYM = {"higher": "≥", "lower": "≤", "band": "≈"}
CAT = q("select * from metric_catalog").set_index("metric_id")


def metric_rows(ms, pid, ctx):
    """One clickable row per metric: name and rating (even Green) both open the metric detail."""
    hdr = st.columns([3, 1.3, 1.1, 1.9, 1.4, 1.4])
    for col, t in zip(hdr, ("Metric", "Value", "Target", "Score", "Rating (click)", "Trend, 3 sprints")):
        col.markdown(f'<span class="muted" style="font-weight:600;text-transform:uppercase;font-size:.72rem">{t}</span>', unsafe_allow_html=True)
    for _, m in ms.iterrows():
        cols = st.columns([3, 1.3, 1.1, 1.9, 1.4, 1.4])
        if not m.measured:
            cols[0].markdown(f'<span class="muted">{m["name"]}</span>', unsafe_allow_html=True)
            cols[1].markdown('<span class="muted">Not available in this project\'s data</span>', unsafe_allow_html=True)
            continue
        with cols[0]:
            st.button(f'{m["name"]}  ›', key=f"mn_{ctx}_{pid}_{m.metric_id}", on_click=go_to, args=("Metric", pid, m.dimension, m.metric_id), use_container_width=True)
        cols[1].markdown(fmt(m.value, m.unit))
        cols[2].markdown(f'<span class="muted">{DIRSYM.get(CAT.loc[m.metric_id, "direction"], "")} {m.target:g}</span>', unsafe_allow_html=True)
        cols[3].markdown(f'{bar(m.score)}<span class="small">{m.score:.0f} / 100</span>', unsafe_allow_html=True)
        with cols[4]:
            score_button(f"{m.status} · {m.score:.0f}", f"mr_{ctx}_{pid}_{m.metric_id}", m.status, "Metric", pid, m.dimension, m.metric_id, round_=True)
        trend = "" if pd.isna(m.delta_score_3) else ("▼ worsening" if m.delta_score_3 <= -10 else "▲ improving" if m.delta_score_3 >= 10 else "● steady")
        cols[5].markdown(f'<span class="muted">{trend}</span>', unsafe_allow_html=True)


# ================================================================== PAGE 0: EXECUTIVE SUMMARY (weekly snapshot, week-on-week movement)
ECOLS = [1.7, 1.15, 0.8, 1.1, 1.1, 1.35, 1.65, 0.85, 0.85]
MILEC = {"Low": RAGC["Green"], "Medium": RAGC["Amber"], "High": RAGC["Red"]}
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]     # fixed categorical order (validated); text stays in ink


def change_html(v):
    if pd.isna(v):
        return ""
    word = weekly.change_word(v)
    col = RAGC["Green"] if word == "up" else RAGC["Red"] if word == "down" else "#5b6b7f"
    return f'<b style="color:{col}">{weekly.fmt_change(v)}</b> <span class="muted">{word}</span>'


def page_executive():
    st.markdown('<div class="page-title">Executive summary</div><div class="page-sub">Each project\'s latest score, its movement since the previous ISO week (Monday to Sunday) and its two risk signals.</div>', unsafe_allow_html=True)
    have = set(q("select name from sqlite_master where type='table'").name)
    if "weekly_snapshots" not in have:
        st.info("No weekly snapshot is stored yet. Run:  python -m rise.pipeline"); return
    et = weekly.executive_table(con())
    if et.empty:
        st.info("No weekly snapshot is stored yet. Run:  python -m rise.pipeline"); return
    legend()
    st.markdown(f'<span class="muted">Week of record: ISO {int(et.iso_year.iloc[0])}-W{int(et.iso_week.iloc[0]):02d} · snapshot taken {et.run_timestamp.max()[:16].replace("T", " ")}</span>', unsafe_allow_html=True)
    STATC = {"Closed": ("#eef1f4", "#33415c"), "Completed": ("#e6f0fb", "#0b4f96"), "In progress": ("#e3f5ea", "#146c3f")}
    heads = ("Project", "Status", "Sprints", "Health", "Week-on-week", "Next-sprint Red", "Milestone risk", "Coverage", "")
    with st.container(border=True, key="extable"):
        hdr = st.columns(ECOLS, vertical_alignment="center")
        for col, t in zip(hdr, heads):
            col.markdown(f'<div class="xh">{t}</div>', unsafe_allow_html=True)
        for _, r in et.iterrows():
            pid = r.project_id
            cols = st.columns(ECOLS, vertical_alignment="center")
            thin = f'<div class="small" style="color:#8a5a00">{r.thin_note}</div>' if r.thin_note else ""
            cols[0].markdown(f'<span class="pname">{r["name"]}</span>{thin}', unsafe_allow_html=True)
            bg, fg = STATC.get(r.status_label, ("#eef1f4", "#33415c"))
            cols[1].markdown(chip(r.status_label, bg, fg=fg), unsafe_allow_html=True)
            done, plan = r.sprint_no, r.planned_sprints
            cols[2].markdown("n/a" if pd.isna(done) else f'<span class="num">{int(done)}</span><span class="muted"> / {"n/a" if pd.isna(plan) else int(plan)}</span>', unsafe_allow_html=True)
            if pd.isna(r.health_score) or r.health_rag not in RAGC or r.health_rag == "n/a":
                cols[3].markdown(chip("No data", RAGC["n/a"]), unsafe_allow_html=True)
            else:
                cols[3].markdown(chip(f"{r.health_rag} · {r.health_score:.0f}", RAGC[r.health_rag], fg="#3b2a00" if r.health_rag == "Amber" else "#fff"), unsafe_allow_html=True)
            cols[4].markdown(change_html(r.wow_change) or '<span class="muted">n/a</span>', unsafe_allow_html=True)
            if r.is_closed or pd.isna(r.risk_pct):
                cols[5].markdown('<span class="muted">n/a</span>', unsafe_allow_html=True)
            else:
                band = r.risk_band_display
                flag = '<div class="small muted">raised by milestone slip</div>' if r.risk_floor_applied else ""
                cols[5].markdown(f'{chip(band, RAGC[{"Low": "Green", "Medium": "Amber", "High": "Red"}[band]], fg="#3b2a00" if band == "Medium" else "#fff")}<span class="num">{r.risk_pct:.0f}%</span>{flag}', unsafe_allow_html=True)
            if r.milestone_risk in MILEC:
                cols[6].markdown(f'{chip(r.milestone_risk, MILEC[r.milestone_risk], fg="#3b2a00" if r.milestone_risk == "Medium" else "#fff")}<span class="muted">{r.milestone_slip_days:.0f} days slip</span>', unsafe_allow_html=True)
            else:
                cols[6].markdown('<span class="muted">n/a</span>', unsafe_allow_html=True)
            cols[7].markdown("n/a" if pd.isna(r.coverage) else f'<span class="num">{r.coverage * 100:.0f}%</span>', unsafe_allow_html=True)
            with cols[8]:
                st.button("Open  ›", key=f"ex_{pid}", on_click=go_to, args=("Project", pid), use_container_width=True)
    st.caption("Status is read from the project master; Sprints is sprints in the data / sprints planned. "
               "Next-sprint Red is n/a for closed or completed projects, which have no next sprint. "
               "Where a milestone slip is High, next-sprint risk is shown at least Medium; the model's percentage itself is unchanged. "
               "Week-on-week change is this week's health minus the previous ISO week's; it is n/a when there is no snapshot for the previous week. "
               "It shows how the score moved, not why: RISE keeps no record of actions taken, so a change is not evidence that an action worked. "
               "Milestone risk comes from the latest schedule variance against the project's own thresholds (Low at or inside target, High beyond critical). "
               "Coverage is the share of the 20 metrics the project's data supplies at its latest sprint.")
    hist = weekly.load_history(con()).merge(PR[["project_id", "name"]], on="project_id", how="left")
    with st.container(border=True):
        st.markdown("**Health score, week by week**")
        hist["week"] = hist.iso_year.astype(int).astype(str) + "-W" + hist.iso_week.astype(int).map("{:02d}".format)
        weeks = sorted(hist.week.unique())
        f = go.Figure()
        f.add_hrect(y0=0, y1=AMBER_MIN, fillcolor=RAGC["Red"], opacity=.05, line_width=0); f.add_hrect(y0=AMBER_MIN, y1=GREEN_MIN, fillcolor=RAGC["Amber"], opacity=.06, line_width=0)
        f.add_hrect(y0=GREEN_MIN, y1=100, fillcolor=RAGC["Green"], opacity=.05, line_width=0)
        ends = []
        for i, pid in enumerate(PR.project_id):
            h = hist[hist.project_id == pid].sort_values("week")
            if h.empty:
                continue
            c = SERIES[i % len(SERIES)]
            ends.append((h.health_score.iloc[-1], h.week.iloc[-1], names[pid]))
            f.add_trace(go.Scatter(x=h.week, y=h.health_score, name=names[pid], mode="lines+markers", line=dict(width=2, color=c), marker=dict(size=9, color=c, line=dict(width=2, color="#fff")),
                                   hovertemplate=f"<b>{names[pid]}</b><br>%{{x}}<br>Health %{{y:.1f}}<extra></extra>"))
        last_y = -1e9
        for y, wk, label in sorted(ends):          # end labels stacked at least 5 points apart so they never overlap
            last_y = max(y, last_y + 5)
            f.add_annotation(x=wk, y=last_y, text=label, showarrow=False, xanchor="left", xshift=10, font=dict(size=11, color="#14213d"))
        f.update_layout(height=360, yaxis=dict(title="Health score", range=[0, 100], gridcolor="#eef1f5"), xaxis=dict(type="category", categoryorder="array", categoryarray=weeks, title="ISO week"),
                        margin=dict(t=10, r=110), plot_bgcolor="white", legend=dict(orientation="h", y=1.12), hovermode="closest")
        plot(f, key="ex_hist")
        if len(weeks) < 2:
            st.caption("Only one week is stored so far; lines appear as weekly runs add snapshots.")


# ================================================================== PAGE 1: PORTFOLIO (matrix; every cell drills down)
PCOLS = [2.3, 1.0, 1, 1, 1, 1, 1.15, 0.9, 0.7]


def page_portfolio():
    st.markdown('<div class="page-title">Portfolio health matrix</div><div class="page-sub">Every coloured cell is clickable. Click a project to open it, or a dimension score to go straight to that dimension.</div>', unsafe_allow_html=True)
    legend()
    st.write("")
    with st.container(border=True):
        hdr = st.columns(PCOLS)
        for col, t in zip(hdr, ["Project", "Health"] + DIMENSIONS + ["Next-sprint risk", "Issues"]):
            col.markdown(f'<span class="muted" style="font-weight:600;text-transform:uppercase;font-size:.72rem">{t}</span>', unsafe_allow_html=True)
        for pid in PR.project_id:
            st.markdown('<hr style="margin:.35rem 0;border:0;border-top:1px solid #e9edf3">', unsafe_allow_html=True)
            r = latest_row(pid)
            v = VS[VS.project_id == pid].iloc[0]
            cols = st.columns(PCOLS)
            with cols[0]:
                st.button(f"{names[pid]}  ›", key=f"pn_{pid}", on_click=go_to, args=("Project", pid), use_container_width=True)
                st.markdown(f'<div class="muted" style="margin:-.3rem 0 0 .4rem">{codes[pid]} · {PR[PR.project_id == pid].methodology.iloc[0]}</div>', unsafe_allow_html=True)
            if r is None:
                cols[1].markdown(chip("No score", "#9aa5b1"), unsafe_allow_html=True)
                cols[2].markdown(f'<div class="banner" style="border-color:{RAGC["Red"]}; background:#e03e3e14; margin:0"><b>Information missing</b><br><span class="small">{v.summary}</span></div>', unsafe_allow_html=True)
                with cols[7]:
                    nav_button("Data gaps", "Agents", pid, key=f"gaps_{pid}")
                continue
            with cols[1]:
                score_button(f"{r.health_score:.0f}", f"hp_{pid}", rag_from_score(r.health_score), "Project", pid, round_=True)
            for col, d in zip(cols[2:7], DIMENSIONS):
                sc = r[f"{d}__score"]
                with col:
                    if pd.isna(sc):
                        st.markdown(chip("No data", "#9aa5b1"), unsafe_allow_html=True)
                    else:
                        score_button(f"{sc:.0f}", f"dc_{pid}_{d}", rag_from_score(sc), "Dimension", pid, d)
            cols[7].markdown(f'<b>{r.risk_pct:.0f}%</b> {chip("", RAGC[RISKRAG(r.risk_pct)])}' + (chip("Early warning", "#b42323") if r.early_warning else ""), unsafe_allow_html=True)
            cols[8].markdown(f"**{int(r.issue_count)}**")
    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        st.markdown("**Needs attention now**")
        top = []
        for pid in PR.project_id:
            r = latest_row(pid)
            if r is None:
                continue
            x = RC[(RC.project_id == pid) & (RC.sprint_no == r.sprint_no) & (RC.severity == "Critical")].sort_values("priority").head(2)
            top += [(pid, t) for _, t in x.iterrows()]
        if not top:
            st.caption("No critical issues open.")
        for pid, t in top[:6]:
            st.button(f"{names[pid]}: {t.metric_name} ({t.dimension}, {t.fix_type}, {t.term} term)  ›", key=f"na_{pid}_{t.metric_id}", on_click=go_to, args=("Metric", pid, t.dimension, t.metric_id), use_container_width=True)
    with c2, st.container(border=True):
        st.markdown("**Data checks (Validator Agent)**")
        for pid in PR.project_id:
            v = VS[VS.project_id == pid].iloc[0]
            col = {"Passed": RAGC["Green"], "Passed with gaps": RAGC["Amber"], "Failed": RAGC["Red"]}[v.status]
            st.markdown(f'{chip(v.status, col)} <b>{names[pid]}</b>', unsafe_allow_html=True)


# ================================================================== PAGE 2: PROJECT (dimensions and every metric)
def page_project():
    pid = st.session_state["pid"]
    if latest_row(pid) is None:
        st.markdown(f'<div class="page-title">{names[pid]}</div>', unsafe_allow_html=True); validator_banner(pid); return
    st.markdown(f'<div class="crumb">Portfolio  ›  {names[pid]}</div>', unsafe_allow_html=True)
    h1, h2, h3 = st.columns([4, 1, 1])
    h1.markdown(f'<div class="page-title">{names[pid]}</div><div class="page-sub">{full[pid]}</div>', unsafe_allow_html=True)
    with h2:
        nav_button("‹  Portfolio", "Portfolio", key="back_pf")
    with h3:
        cur = sprint_picker(pid)
    validator_banner(pid)
    ms_cur = MS[(MS.project_id == pid) & (MS.sprint_no == cur.sprint_no)]
    note = weekly.thin_data_note(ms_cur.measured.mean() if len(ms_cur) else np.nan)
    if note:
        st.markdown(f'<div class="banner" style="border-color:{RAGC["Amber"]}; background:#f2a90014"><b>{note}</b></div>', unsafe_allow_html=True)
    a, b, c = st.columns([1.1, 1.1, 2])
    with a, st.container(border=True):
        plot(health_gauge(cur.health_score, 215, f"Health score ({cur.sprint_id})"), key="pj_h")
        st.markdown(rag_chip(rag_from_score(cur.health_score)), unsafe_allow_html=True)
    with b, st.container(border=True):
        plot(risk_gauge(cur.risk_pct, 215), key="pj_r")
        st.markdown(f'{chip(cur.risk_band + " risk", RAGC[RISKRAG(cur.risk_pct)])}', unsafe_allow_html=True)
    with c, st.container(border=True):
        st.markdown(f"**Summary**  \n{cur.narrative}")
        sv = ms_cur[ms_cur.metric_id == "schedule_variance_days"]
        if len(sv) and bool(sv.measured.iloc[0]):
            mb = weekly.milestone_band(sv.value.iloc[0], sv.target.iloc[0], sv.critical.iloc[0])
            st.markdown(f'<span class="muted">Milestone risk (separate from next-sprint Red): {chip(mb, MILEC[mb])} {sv.value.iloc[0]:.0f} days schedule slip at {cur.sprint_id}.</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="muted">Milestone risk: n/a (no schedule variance in this project\'s data).</span>', unsafe_allow_html=True)
        if cur.label_rag:
            st.markdown(f'<span class="muted">The project team\'s own assessment for this sprint: <b>{cur.label_rag}</b>. Early warning: <b>{"yes" if cur.early_warning else "no"}</b>.</span>', unsafe_allow_html=True)
    st.markdown("### Score by dimension")
    st.caption("Click a dimension's score to see its issues, reasons and fixes, or a metric below to see what sits behind its rating, Green included.")
    ms = MS[(MS.project_id == pid) & (MS.sprint_no == cur.sprint_no)]
    hdr = st.columns([2.2, 3, 1.3, 1.3, 1, 1.2])
    for col, t in zip(hdr, ("Dimension", "Score", "Rating (click)", "Next-sprint risk", "Issues", "Data coverage")):
        col.markdown(f'<span class="muted" style="font-weight:600;text-transform:uppercase;font-size:.72rem">{t}</span>', unsafe_allow_html=True)
    for d in DIMENSIONS:
        sc, rk, cov, ni = cur[f"{d}__score"], cur[f"{d}__risk"], cur[f"{d}__coverage"], int(cur[f"{d}__issues"])
        cols = st.columns([2.2, 3, 1.3, 1.3, 1, 1.2])
        with cols[0]:
            st.button(f"{d}  ›", key=f"dim_{d}", on_click=go_to, args=("Dimension", pid, d), use_container_width=True)
        cols[1].markdown(f'{bar(sc)}<span class="small"><b>{"n/a" if pd.isna(sc) else f"{sc:.0f}"}</b> / 100</span>', unsafe_allow_html=True)
        with cols[2]:
            if pd.isna(sc):
                st.markdown(chip("No data", "#9aa5b1"), unsafe_allow_html=True)
            else:
                score_button(f"{rag_from_score(sc)} · {sc:.0f}", f"dr_{pid}_{d}", rag_from_score(sc), "Dimension", pid, d, round_=True)
        cols[3].markdown("n/a" if pd.isna(rk) else f'{rk:.0f}% {chip("", RAGC[RISKRAG(rk)])}', unsafe_allow_html=True)
        cols[4].markdown(f"**{ni}**")
        cols[5].markdown(f"{cov * 100:.0f}%")
    st.markdown("### Metrics by dimension")
    for d in DIMENSIONS:
        sc = cur[f"{d}__score"]
        with st.container(border=True):
            st.markdown(f'**{d}** {rag_chip(rag_from_score(sc)) if pd.notna(sc) else chip("No data", "#9aa5b1")} <span class="muted">{DIMDESC[d]}</span>', unsafe_allow_html=True)
            metric_rows(ms[ms.dimension == d], pid, "pj")
    st.session_state["_cur_sprint"] = int(cur.sprint_no)


# ================================================================== PAGE 3: DIMENSION DRILL-THROUGH (metrics, issues, reasons, fixes)
def page_dimension():
    pid, dim = st.session_state["pid"], st.session_state.get("dim") or DIMENSIONS[0]
    d = SC[SC.project_id == pid].sort_values("sprint_no")
    n = st.session_state.get(f"sp_{pid}", d.sprint_no.iloc[-1])
    cur = d[d.sprint_no == n].iloc[0]
    st.markdown(f'<div class="crumb">Portfolio  ›  {names[pid]}  ›  {dim}</div>', unsafe_allow_html=True)
    t1, t2 = st.columns([4, 1])
    t1.markdown(f'<div class="page-title">{dim}</div><div class="page-sub">{names[pid]} · {cur.sprint_id} · {DIMDESC[dim]}</div>', unsafe_allow_html=True)
    with t2:
        nav_button("‹  Back to project", "Project", pid, key="back_p")
    tabs = st.columns(len(DIMENSIONS))
    for col, dd in zip(tabs, DIMENSIONS):
        with col:
            st.button(dd, key=f"tab_{dd}", on_click=go_to, args=("Dimension", pid, dd), type="primary" if dd == dim else "secondary", use_container_width=True)
    sc, rk, cov, ni = cur[f"{dim}__score"], cur[f"{dim}__risk"], cur[f"{dim}__coverage"], int(cur[f"{dim}__issues"])
    if pd.isna(sc):
        st.markdown(f'<div class="banner" style="border-color:{RAGC["n/a"]}; background:#9aa5b114"><b>No data for {dim}</b><br><span class="small">{cur[f"{dim}__summary"]}</span></div>', unsafe_allow_html=True)
        miss = VF[(VF.project_id == pid) & (VF.area == dim)]
        for _, r in miss.iterrows():
            st.markdown(f"- {r.message} *Needed:* {r.action}")
        return
    a, b = st.columns([1, 2.4])
    with a, st.container(border=True):
        plot(health_gauge(sc, 210, f"{dim} score"), key="dm_g")
        st.markdown(f'{rag_chip(rag_from_score(sc))}{chip(f"{ni} issue(s)", "#4a6280")}{chip(f"{cov * 100:.0f}% data", "#4a6280")}', unsafe_allow_html=True)
    with b, st.container(border=True):
        st.markdown(f"**What this means**  \n{cur[f'{dim}__summary']}")
        if pd.notna(rk):
            st.markdown(f'<span class="muted">Dimension risk signal: <b>{rk:.0f}%</b> chance of the project turning Red next sprint.</span>', unsafe_allow_html=True)
        st.markdown('<span class="muted">Fixes below are indicative starting points drawn from common agile and PMO practice. Validate them with the team before acting.</span>', unsafe_allow_html=True)
    ms = MS[(MS.project_id == pid) & (MS.sprint_no == n) & (MS.dimension == dim)]
    recs = RC[(RC.project_id == pid) & (RC.sprint_no == n) & (RC.dimension == dim)].sort_values("priority")
    st.markdown(f"### Metrics in {dim}")
    st.caption("Click any metric or rating, Green ones too, to see the evidence behind it.")
    with st.container(border=True):
        metric_rows(ms, pid, "dm")
    st.markdown(f"### Issues ({len(recs)})")
    if recs.empty:
        st.success("No issues in this dimension: every measured metric is Green.")
    for _, x in recs.iterrows():
        with st.container(border=True):
            top = st.columns([5, 1.2])
            top[0].markdown(f'{chip(x.severity, SEV[x.severity])}{rag_chip(x.status)} <span class="pname">{x.metric_name}</span> <span class="muted">· overall priority #{int(x.priority)}</span>', unsafe_allow_html=True)
            top[1].markdown(f'<div style="text-align:right" class="small">Expected health gain<br><b style="font-size:1.1rem;color:#1e9e5a">+{x.expected_health_gain:.1f} pts</b></div>', unsafe_allow_html=True)
            left, right = st.columns([1.15, 1.5])
            with left:
                st.markdown("**Why this is an issue**")
                for r in json.loads(x.reasons):
                    st.markdown(f"- {r}")
                h = MS[(MS.project_id == pid) & (MS.metric_id == x.metric_id) & (MS.sprint_no <= n)].sort_values("sprint_no")
                row = ms[ms.metric_id == x.metric_id].iloc[0]
                f = go.Figure(go.Scatter(x=h.sprint_id, y=h.value, mode="lines+markers", line=dict(color="#0b6bcb", width=2.5), name=x.metric_name))
                for k, col in (("target", "#1e9e5a"), ("warning", "#f2a900"), ("critical", "#e03e3e")):
                    f.add_hline(y=row[k], line_dash="dot", line_color=col, annotation_text=k, annotation_font_size=10)
                f.update_layout(height=190, margin=dict(l=8, r=8, t=8, b=8), yaxis_title=row["unit"], showlegend=False, plot_bgcolor="white")
                plot(f, key=f"tr_{x.metric_id}")
            with right:
                st.markdown("**Recommended fixes**")
                for a in json.loads(x.actions):
                    term_col = "#0f8f8f" if a["term"] == "Short" else "#6b4fbb"
                    st.markdown(f'{chip(a["fix_type"], FIXC.get(a["fix_type"], "#4a6280"))}{chip(a["term"] + " term", term_col)}{horizon_chip(a)}<div style="margin:.25rem 0 .1rem 0">{a["action"]}</div>'
                                f'<div class="muted small" style="margin-bottom:.7rem">Owner: {a["owner"]} · Effort: {a["effort"]}</div>', unsafe_allow_html=True)
            st.button(f"Open {x.metric_name} detail  ›", key=f"open_{x.metric_id}", on_click=go_to, args=("Metric", pid, dim, x.metric_id))
            ev, docs = json.loads(x.evidence_rows), json.loads(x.documents)
            with st.expander("Underlying evidence: records and project documents"):
                st.caption(f"How this metric is derived: {x.evidence_source or 'n/a'}")
                if ev:
                    show_table(pd.DataFrame(ev), max_height=360)
                else:
                    st.caption("No record-level rows are stored for this metric.")
                for dd in docs:
                    st.markdown(f"> {dd['snippet']}  \n> <span class='muted'>{dd['source']} ({dd['sprint_id']})</span>", unsafe_allow_html=True)
    miss = ms[~ms.measured]
    if len(miss):
        st.markdown("### Not available")
        st.markdown("These metrics could not be calculated from this project's data: " + ", ".join(f"**{m['name']}**" for _, m in miss.iterrows()) + ".")


# ================================================================== PAGE 4: METRIC DETAIL (why it is Green, Amber or Red)
def explain_ok(m, h, dim_w_share):
    """Plain-language support for a metric that is NOT an issue (score >= 90), built only from its data and thresholds."""
    d = CAT.loc[m.metric_id, "direction"]
    word = {"higher": "at least", "lower": "at most", "band": "close to"}[d]
    out = [f"{m['name']} is {fmt(m.value, m.unit)} against a target of {word} {m.target:g} {m.unit}: it meets or is within 10% of the way to target, so its metric score is {m.score:.0f}/100 (Green starts at 90)."]
    streak = 0
    for sc in reversed(h.score.tolist()):
        if pd.notna(sc) and sc >= GREEN_MIN:
            streak += 1
        else:
            break
    if streak > 1:
        out.append(f"It has been Green for {streak} sprint(s) in a row (as of {h.sprint_id.iloc[-1]}).")
    elif len(h) > 1:
        out.append("It has only just reached Green; watch the next sprint before treating it as stable.")
    if pd.notna(m.delta_score_3):
        out.append(("It is improving: score up " + f"{m.delta_score_3:.0f}" + " points over 3 sprints.") if m.delta_score_3 >= 10 else
                   ("Caution: score is down " + f"{abs(m.delta_score_3):.0f}" + " points over 3 sprints even though it is still Green.") if m.delta_score_3 <= -10 else "It has been steady over the last 3 sprints.")
    if d in ("higher", "lower"):
        v90 = m.target + 0.25 * (m.warning - m.target)
        out.append(f"It would drop out of Green if it moved past {v90:.1f} {m.unit} (warning level is {m.warning:g}, critical {m.critical:g}).")
    out.append(f"It carries {dim_w_share * 100:.0f}% of the {m.dimension} score.")
    return out


def page_metric():
    pid, dim, mid = st.session_state["pid"], st.session_state.get("dim"), st.session_state.get("mid")
    if mid is None or mid not in CAT.index:
        go_to("Project", pid); st.rerun()
    dim = CAT.loc[mid, "dimension"]
    d = SC[SC.project_id == pid].sort_values("sprint_no")
    n = st.session_state.get(f"sp_{pid}", d.sprint_no.iloc[-1])
    cur = d[d.sprint_no == n].iloc[0]
    h = MS[(MS.project_id == pid) & (MS.metric_id == mid) & (MS.sprint_no <= n)].sort_values("sprint_no")
    row = h[h.sprint_no == n]
    st.markdown(f'<div class="crumb">Portfolio  ›  {names[pid]}  ›  {dim}  ›  {CAT.loc[mid, "name"]}</div>', unsafe_allow_html=True)
    t1, t2, t3 = st.columns([4, 1, 1])
    t1.markdown(f'<div class="page-title">{CAT.loc[mid, "name"]}</div><div class="page-sub">{names[pid]} · {cur.sprint_id} · {CAT.loc[mid, "definition"]}</div>', unsafe_allow_html=True)
    with t2:
        nav_button(f"‹  {dim}", "Dimension", pid, dim, key="mb_dim")
    with t3:
        nav_button("‹  Project", "Project", pid, key="mb_proj")
    if row.empty or not bool(row.iloc[0].measured):
        st.markdown(f'<div class="banner" style="border-color:{RAGC["n/a"]}; background:#9aa5b114"><b>Not available</b><br><span class="small">This project\'s data does not contain {CAT.loc[mid, "name"]} at this sprint. RISE does not estimate missing values.</span></div>', unsafe_allow_html=True)
        mp = q(f"select * from metric_mapping where project_id='{pid}' and metric_id='{mid}'")
        if len(mp):
            st.markdown(f"Status: **{mp.status.iloc[0]}**. {mp.derivation.iloc[0]}")
        return
    m = row.iloc[0]
    cat = CAT.reset_index()
    dw = CAT[CAT.dimension == dim].weight
    share = float(CAT.loc[mid, "weight"] / dw.sum())
    rag = m.status
    a, b = st.columns([1, 2.4])
    with a, st.container(border=True):
        plot(health_gauge(m.score, 210, "Metric score"), key="mt_g")
        st.markdown(f'{rag_chip(rag)}{chip(m.severity, SEV[m.severity]) if m.is_issue else ""}', unsafe_allow_html=True)
        st.markdown(f'<div class="small muted">Value <b>{fmt(m.value, m.unit)}</b><br>Target {DIRSYM[CAT.loc[mid, "direction"]]} {m.target:g} · Warning {m.warning:g} · Critical {m.critical:g}<br>Thresholds: {m.threshold_source}</div>', unsafe_allow_html=True)
    with b, st.container(border=True):
        title = f"Why this is {rag}" if not m.is_issue else f"Why this is an issue ({rag})"
        st.markdown(f"**{title}**")
        rec = RC[(RC.project_id == pid) & (RC.sprint_no == n) & (RC.metric_id == mid)]
        reasons = json.loads(rec.iloc[0].reasons) if len(rec) else explain_ok(m, h, share)
        for r in reasons:
            st.markdown(f"- {r}")
    f = go.Figure(go.Scatter(x=h.sprint_id, y=h.value, mode="lines+markers", line=dict(color="#0b6bcb", width=2.5), name=m["name"]))
    for k, col in (("target", "#1e9e5a"), ("warning", "#f2a900"), ("critical", "#e03e3e")):
        f.add_hline(y=m[k], line_dash="dot", line_color=col, annotation_text=k, annotation_font_size=10)
    f.update_layout(height=260, margin=dict(l=8, r=8, t=10, b=8), yaxis_title=m.unit, showlegend=False, plot_bgcolor="white")
    with st.container(border=True):
        st.markdown("**Trend against thresholds**")
        plot(f, key="mt_tr")
    if len(rec):
        x = rec.iloc[0]
        with st.container(border=True):
            st.markdown("**Recommended fixes** " + '<span class="muted">(indicative; validate with the team)</span>', unsafe_allow_html=True)
            for a_ in json.loads(x.actions):
                term_col = "#0f8f8f" if a_["term"] == "Short" else "#6b4fbb"
                st.markdown(f'{chip(a_["fix_type"], FIXC.get(a_["fix_type"], "#4a6280"))}{chip(a_["term"] + " term", term_col)}{horizon_chip(a_)}<div style="margin:.25rem 0 .1rem 0">{a_["action"]}</div>'
                            f'<div class="muted small" style="margin-bottom:.7rem">Owner: {a_["owner"]} · Effort: {a_["effort"]}</div>', unsafe_allow_html=True)
            st.markdown(f'<span class="small">Expected health gain if fixed: <b style="color:#1e9e5a">+{x.expected_health_gain:.1f} pts</b></span>', unsafe_allow_html=True)
    else:
        with st.container(border=True):
            st.markdown("**Keep it Green**")
            st.markdown("No fix is needed. Keep doing what is working, and re-check each sprint: this metric becomes an issue only if its score falls below 90.")
    mp = q(f"select * from metric_mapping where project_id='{pid}' and metric_id='{mid}'")
    with st.container(border=True):
        st.markdown("**Where this number comes from**")
        if len(mp):
            r0 = mp.iloc[0]
            st.markdown(f"- Source: {r0.derivation}\n- Data status: **{r0.status}**, available in {int(r0.sprints_with_data)} of {int(r0.sprints_total)} sprints\n- Definition: {r0.standard_definition}")
        ev = q(f"select sprint_id, record from evidence where project_id='{pid}' and metric_id='{mid}'")
        if len(ev):
            sids = h.sprint_id.tolist()[-3:]
            e2 = ev[ev.sprint_id.isin(sids)]
            e2 = e2 if len(e2) else ev.head(15)
            st.caption(f"Underlying records (latest sprints: {', '.join(sids)})")
            show_table(pd.DataFrame([json.loads(r) for r in e2.record.head(40)]), max_height=420)
        else:
            st.caption("No record-level rows are stored for this metric.")
        hits = get_kb().search(pid, CAT.loc[mid, "name"], int(n), k=3)
        if hits:
            st.caption("Related project documents (dated on or before this sprint)")
        for hit in hits:
            st.markdown(f"> {hit['snippet']}  \n> <span class='muted'>{hit['source']} ({hit['sprint_id']})</span>", unsafe_allow_html=True)


# ================================================================== PAGE: ACTION PLAN
def page_actions():
    st.markdown('<div class="page-title">Action plan</div><div class="page-sub">Every open issue at each project\'s latest sprint, with its fix type and term. Filter to build a plan.</div>', unsafe_allow_html=True)
    rows = []
    for p in PR.project_id:
        r = latest_row(p)
        if r is None:
            continue
        x = RC[(RC.project_id == p) & (RC.sprint_no == r.sprint_no)]
        for _, i in x.iterrows():
            for a in json.loads(i.actions):
                rows.append(dict(Project=names[p], Sprint=i.sprint_id, Dimension=i.dimension, Issue=i.metric_name, Severity=i.severity, **{"Fix type": a["fix_type"], "Term": a["term"] + " term", "Horizon": a.get("horizon") or TERM_TO_HORIZON[a["term"]]},
                                 Recommendation=a["action"], Owner=a["owner"], Effort=a["effort"], **{"Health gain (pts)": i.expected_health_gain}))
    df = pd.DataFrame(rows)
    if df.empty:
        st.info("No open issues."); return
    c = st.columns(6)
    pf = c[0].multiselect("Project", sorted(df.Project.unique()))
    df_ = df
    sf = c[1].multiselect("Severity", ["Critical", "High", "Medium"])
    ff = c[2].multiselect("Fix type", sorted(df["Fix type"].unique()))
    tf = c[3].multiselect("Term", ["Short term", "Long term"])
    dfm = c[4].multiselect("Dimension", DIMENSIONS)
    hf = c[5].multiselect("Horizon", ["This week", "Before release", "After release"])
    for col, vals in (("Project", pf), ("Severity", sf), ("Fix type", ff), ("Term", tf), ("Dimension", dfm), ("Horizon", hf)):
        if vals:
            df_ = df_[df_[col].isin(vals)]
    st.caption(f"{len(df_)} recommended action(s) across {df_.Issue.nunique()} issue(s).")
    order = {"Critical": 0, "High": 1, "Medium": 2}
    df_ = df_.sort_values(["Severity", "Health gain (pts)"], key=lambda s: s.map(order) if s.name == "Severity" else -s)
    show_table(df_, max_height=560, drop=())


# ================================================================== PAGE: TRENDS
def page_trends():
    pid = st.session_state["pid"]
    st.markdown(f'<div class="page-title">Trends</div><div class="page-sub">{names[pid]}: health, risk and dimension scores sprint by sprint.</div>', unsafe_allow_html=True)
    d = SC[SC.project_id == pid].sort_values("sprint_no")
    if d.empty:
        validator_banner(pid); return
    with st.container(border=True):
        f = go.Figure()
        f.add_hrect(y0=0, y1=AMBER_MIN, fillcolor=RAGC["Red"], opacity=.07, line_width=0); f.add_hrect(y0=AMBER_MIN, y1=GREEN_MIN, fillcolor=RAGC["Amber"], opacity=.08, line_width=0)
        f.add_hrect(y0=GREEN_MIN, y1=100, fillcolor=RAGC["Green"], opacity=.07, line_width=0)
        f.add_trace(go.Scatter(x=d.sprint_id, y=d.health_score, name="Health score", line=dict(width=4, color="#14213d")))
        f.add_trace(go.Scatter(x=d.sprint_id, y=d.risk_pct, name="Next-sprint Red risk %", yaxis="y2", line=dict(dash="dash", color="#e03e3e")))
        red = d[d.label_rag == "Red"]
        f.add_trace(go.Scatter(x=red.sprint_id, y=red.health_score, mode="markers", name="PMO label Red", marker=dict(color="#e03e3e", size=12, symbol="x")))
        f.update_layout(height=380, yaxis=dict(title="Health score", range=[0, 100]), yaxis2=dict(title="Risk %", overlaying="y", side="right", range=[0, 100]), margin=dict(t=10), plot_bgcolor="white", legend=dict(orientation="h", y=1.12))
        plot(f, key="tr1")
    with st.container(border=True):
        g = go.Figure()
        for dim in DIMENSIONS:
            g.add_trace(go.Scatter(x=d.sprint_id, y=d[f"{dim}__score"], name=dim, mode="lines+markers"))
        g.update_layout(height=340, yaxis=dict(title="Dimension score", range=[0, 100]), margin=dict(t=10), plot_bgcolor="white", legend=dict(orientation="h", y=1.15))
        plot(g, key="tr2")


# ================================================================== PAGE: AGENT PIPELINE
def page_agents():
    pid = st.session_state["pid"]
    st.markdown(f'<div class="page-title">Agent pipeline</div><div class="page-sub">What each RISE agent did for {names[pid]}. Select a project in the sidebar.</div>', unsafe_allow_html=True)
    ar = q("select * from agent_runs")
    ar = ar[ar.project_id == pid]
    stage_color = {"Passed": RAGC["Green"], "Passed with gaps": RAGC["Amber"], "Failed": RAGC["Red"], "Completed": RAGC["Green"], "Skipped": RAGC["n/a"]}
    def stage_html(n, title, rows):
        if rows.empty:
            return ""
        status = rows.status.iloc[0] if len(rows) == 1 else ("Completed" if (rows.status == "Completed").all() else rows.status.iloc[0])
        msg = rows.message.iloc[0] if len(rows) == 1 else f"{len(rows)} domain agents ran"
        return f'<div class="step" style="border-top-color:{stage_color.get(status, "#9aa5b1")}"><div class="n">Stage {n}</div><div class="a">{title}</div><div class="small">{rag_chip(status) if status in RAGC else chip(status, stage_color.get(status, "#4a6280"))}</div><div class="muted small" style="margin-top:4px">{msg[:140]}</div></div>'
    html = '<div class="flow">' + stage_html(1, "Validator Agent", ar[ar.agent == "Validator Agent"]) + stage_html(2, "Data Processor Agent", ar[ar.agent == "Data Processor Agent"]) + \
           stage_html(3, "Execution agents", ar[ar.agent.str.endswith(" Agent") & ~ar.agent.isin(["Validator Agent", "Data Processor Agent"]) | (ar.agent == "Execution agents")]) + \
           stage_html(4, "Recommendation Engine", ar[ar.agent == "Recommendation Engine"]) + "</div>"
    st.markdown(html, unsafe_allow_html=True)
    t = st.tabs(["1 · Validator", "2 · Data Processor", "3 · Execution agents", "4 · Recommendation Engine"])
    with t[0]:
        validator_banner(pid)
        f = VF[VF.project_id == pid]
        if len(f):
            show_table(f[["severity", "area", "message", "action"]], labels={"message": "Finding", "action": "What would fix it"})
        st.caption("The Validator only blocks on basic metadata (identity, sprint calendar, a minimum amount of usable data). Missing metrics are expected in a project that is still in progress and are listed as gaps.")
    with t[1]:
        for _, r in q("select * from processing_log").query("project_id == @pid").iterrows():
            st.markdown(f"{int(r.step)}. {r.note}")
        mp = q("select * from metric_mapping").query("project_id == @pid")
        show_table(mp[["dimension", "metric", "status", "sprints_with_data", "sprints_total", "threshold_source", "derivation"]],
                   labels={"metric": "Standard metric", "status": "Mapping", "sprints_total": "Sprints", "threshold_source": "Thresholds", "derivation": "Derived from"})
    with t[2]:
        for _, r in ar[ar.agent.str.endswith(" Agent") & ~ar.agent.isin(["Validator Agent", "Data Processor Agent"])].iterrows():
            det = json.loads(r.details)
            st.markdown(f'**{r.agent}** {rag_chip(det.get("rag", "n/a"))} <span class="muted">· {det.get("issues", 0)} issue(s) · {det.get("coverage", 0) * 100:.0f}% data coverage</span><br><span class="small">{r.message}</span>', unsafe_allow_html=True)
    with t[3]:
        for _, r in ar[ar.agent == "Recommendation Engine"].iterrows():
            st.markdown(r.message)
        st.caption("Playbook: config/playbook.yaml. Each fix carries a fix type and a short/long term tag.")


# ================================================================== PAGE: MODEL
def page_model():
    st.markdown('<div class="page-title">Model & validation</div><div class="page-sub">How the next-sprint Red probability is produced and how well it performs on projects it has not seen.</div>', unsafe_allow_html=True)
    mm = q("select * from model_metrics").set_index("key").value.map(json.loads)
    a, b, c, d = st.columns(4)
    for col, (l, v) in zip((a, b, c, d), (("Out-of-fold AUC (model)", f"{mm['auc_model']:.2f}"), ("AUC, health score alone", f"{mm['auc_health_score_only']:.2f}"),
                                          ("Red onsets flagged ahead", f"{mm['onsets_flagged']} of {mm['onsets']}"), ("False-alarm rate", f"{mm['false_alarm_rate'] * 100:.0f}%"))):
        col.markdown(f'<div class="kpi"><div class="l">{l}</div><div class="v">{v}</div></div>', unsafe_allow_html=True)
    st.write("")
    st.info("Validation is leave-one-project-out: every score shown was produced by a model that never saw that project. "
            f"{mm['n_rows']} labelled sprint transitions, {mm['n_red_next']} followed by a Red sprint. Two of five projects (P3, P5) have no Red sprint, so AUC is pooled. "
            "Treat the probabilities as directional: five projects is a small training set.")
    if "trend_terms_kept" in mm:
        kept = bool(mm["trend_terms_kept"])
        gain = mm["auc_with_trend"] - mm["auc_without_trend"]
        with st.container(border=True):
            st.markdown("**Trend-term gate**")
            st.markdown(f"The 5 dimension-trend terms stay in the model only if they add more than {mm['trend_gate']:.2f} out-of-fold AUC to the 20 metric shortfalls.  \n"
                        f"- Metric shortfalls only: AUC **{mm['auc_without_trend']:.3f}**\n- Metric shortfalls plus trend: AUC **{mm['auc_with_trend']:.3f}** (gain {gain:+.3f})\n"
                        f"- Shipped: **{'shortfalls plus trend (trend terms kept)' if kept else 'shortfalls only (trend terms dropped)'}**  \n"
                        f"For reference, ranking sprints by the health score alone gives AUC {mm['auc_health_score_only']:.3f}, higher than either model on this data.")
    st.write("**Per-project AUC:** " + ", ".join(f"{k}: {'n/a (no Red)' if v is None else f'{v:.2f}'}" for k, v in mm["auc_by_project"].items()))
    co = q("select * from model_coefs").sort_values("coefficient")
    co = co[co.coefficient > 1e-6]
    with st.container(border=True):
        f = go.Figure(go.Bar(x=co.coefficient, y=co.feature.str.replace("short__", "shortfall: ").str.replace("trend__", "trend: "), orientation="h", marker_color="#0b6bcb"))
        f.update_layout(height=max(300, 24 * len(co)), margin=dict(t=10), xaxis_title="Weight in the risk model (standardised, non-negative)", plot_bgcolor="white")
        plot(f, key="md1")
    st.markdown("**Red onsets in the history and how early RISE flagged them**")
    on = q("select * from model_onsets")
    on.insert(0, "Project", on.project_id.map(names).fillna(on.project_id))
    on["risk_one_sprint_before"] = on.risk_one_sprint_before * 100
    show_table(on, labels={"onset_sprint": "Red onset (sprint no.)", "lead_sprints": "Flagged early by (sprints)", "risk_one_sprint_before": "Risk one sprint before (%)"})


# ================================================================== PAGE: DATA & COVERAGE
@st.cache_resource
@st.cache_resource
def get_kb():
    return KnowledgeBase(q("select * from docs"))


COVC = {"Measured": ("#1e9e5a", "#fff"), "Proxy": ("#f2a900", "#3b2a00"), "Absent": ("#e03e3e", "#fff"), "Not checked": ("#9aa5b1", "#fff")}


def cov_chip(w):
    bg, fg = COVC[w]
    return f'<span class="chip" style="background:{bg};color:{fg}">{w}</span>'


def page_data():
    pid = st.session_state["pid"]
    st.markdown('<div class="page-title">Data & coverage</div><div class="page-sub">What each project actually provides. Missing metrics stay blank and proxies are labelled; RISE never fabricates data.</div>', unsafe_allow_html=True)
    mp = q("select * from metric_mapping")
    cg = coverage_grid(mp, q("select * from data_notes"))
    grid = {(r.project_id, r.metric_id): (r.coverage, r.reason) for r in cg.itertuples()}
    with st.container(border=True):
        st.markdown("**Coverage grid: Measured, Proxy or Absent, per project and metric**")
        heads = "".join(f"<th>{names.get(p, p)}</th>" for p in PR.project_id)
        body = []
        for d in DIMENSIONS:
            body.append(f'<tr class="dimrow"><td colspan="{len(PR) + 1}">{d}</td></tr>')
            for mid, row in CAT[CAT.dimension == d].iterrows():
                cells = "".join(f"<td title=\"{html.escape(grid.get((p, mid), ('', ''))[1])}\">{cov_chip(grid.get((p, mid), ('Not checked', ''))[0])}</td>" for p in PR.project_id)
                body.append(f"<tr><td>{row['name']}</td>{cells}</tr>")
        st.markdown(f'<table class="t"><tr><th>Metric</th>{heads}</tr>{"".join(body)}</table>', unsafe_allow_html=True)
        st.markdown('<span class="muted">Measured: a value from the project\'s own records in more than one sprint. Proxy: derived indirectly, forecast, or a single snapshot (the derivation or a data note names the proxy). '
                    'Absent: the data cannot supply it, so it stays blank and is not filled in. Hover a cell for how it is derived. Not checked: the project failed validation.</span>', unsafe_allow_html=True)
    st.markdown(f"#### {names[pid]}: notes and source files")
    for n in q(f"select note from data_notes where project_id='{pid}'").note:
        st.markdown(f"- {n}")
    fc = q(f"select file, type, kb from file_catalog where project_id='{pid}'")
    show_table(fc, max_height=320) if len(fc) else None
    st.markdown("#### Search the project documents (knowledge base)")
    query = st.text_input("Ask about the project, for example 'why was the release delayed' or 'attrition'")
    if query:
        for h in get_kb().search(pid, query, 999, k=5):
            st.markdown(f"> {h['snippet']}  \n> <span class='muted'>{h['source']} ({h['sprint_id']}), relevance {h['score']}</span>", unsafe_allow_html=True)


# ------------------------------------------------------------------ Refresh button (top right): re-runs the analysis on everything in Project_Data
st.markdown("""<style>
.st-key-refresh_btn {position: fixed; top: .55rem; right: 7rem; z-index: 1000010; width: auto !important;}
.st-key-refresh_btn button {background: #0b6bcb; color: #fff; border: 0; border-radius: 8px; font-weight: 600; padding: .35rem 1rem; min-height: 2.2rem;}
.st-key-refresh_btn button:hover {background: #0959a8; color: #fff;}
</style>""", unsafe_allow_html=True)


def do_refresh():
    from rise.refresh import refresh
    with st.spinner("Refreshing: reading Project_Data, validating, scoring and generating recommendations for every project (about 30 seconds)..."):
        res = refresh(before_replace=lambda: con().close())
    if res["ok"]:
        st.cache_resource.clear(); st.cache_data.clear()
    st.session_state["_flash"] = res
    st.rerun()


if st.button("⟳  Refresh data", key="refresh_btn", help="Re-run the analysis for every project folder currently in Project_Data"):
    do_refresh()
flash = st.session_state.pop("_flash", None)
if flash:
    (st.success if flash["ok"] else st.error)(f"{flash['message']}" + (f" Took {flash['seconds']:.0f}s." if flash["ok"] else ""))
    for w in flash["warnings"]:
        st.warning(w)

PAGES = {"Executive": page_executive, "Portfolio": page_portfolio, "Project": page_project, "Dimension": page_dimension, "Metric": page_metric, "Actions": page_actions, "Trends": page_trends,
         "Agents": page_agents, "Model": page_model, "Data": page_data}
PAGES[st.session_state["page"]]()
flush_css()
