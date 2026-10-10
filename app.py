"""RISE - Risk Intelligence Signal Engine. Streamlit dashboard.   Run:  streamlit run app.py"""
from __future__ import annotations
import json, os, re, sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from rise.schema import DIMENSIONS, ROOT
from rise.ingest import DB_PATH, DEPLOY_DB
from rise.knowledge import KnowledgeBase, sprint_no

st.set_page_config(page_title="RISE - Risk Intelligence Signal Engine", page_icon="🛰️", layout="wide")
RAGC = {"Green": "#2e9e5b", "Amber": "#e0a100", "Red": "#d64545", "n/a": "#9aa0a6"}
BAND = {"Low": "Green", "Medium": "Amber", "High": "Red"}

st.markdown("""<style>
.block-container{padding-top:1.4rem}
.card{border:1px solid rgba(128,128,128,.25);border-radius:12px;padding:14px 16px;height:100%}
.big{font-size:2.1rem;font-weight:700;line-height:1.1}
.pill{display:inline-block;padding:2px 10px;border-radius:999px;color:#fff;font-size:.78rem;font-weight:600}
.muted{opacity:.7;font-size:.85rem}
</style>""", unsafe_allow_html=True)


def pill(t, rag):
    return f'<span class="pill" style="background:{RAGC.get(rag, "#888")}">{t}</span>'


# ------------------------------------------------------------------ optional password gate (set RISE_PASSWORD on the host)
if os.environ.get("RISE_PASSWORD") and not st.session_state.get("ok"):
    st.title("🛰️ RISE")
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
def q(sql: str, _v=0) -> pd.DataFrame:
    return pd.read_sql(sql, con())


SC, MS, RC, PR = q("select * from scorecard"), q("select * from metric_state"), q("select * from recommendations"), q("select * from projects")
names = dict(zip(PR.project_id, PR.name))
full = dict(zip(PR.project_id, PR.project_name))


def fmt(v, unit=""):
    return "n/a" if pd.isna(v) else (f"{v:,.1f} {unit}" if abs(v) < 1000 else f"{v:,.0f} {unit}").strip()


def gauge(value, title, steps_good_high=True, suffix=""):
    steps = ([{"range": [0, 55], "color": "#f3c7c7"}, {"range": [55, 75], "color": "#f6e7b8"}, {"range": [75, 100], "color": "#cdebd8"}] if steps_good_high
             else [{"range": [0, 15], "color": "#cdebd8"}, {"range": [15, 35], "color": "#f6e7b8"}, {"range": [35, 100], "color": "#f3c7c7"}])
    f = go.Figure(go.Indicator(mode="gauge+number", value=None if pd.isna(value) else float(value), number={"suffix": suffix, "valueformat": ".0f", "font": {"size": 34}},
                               title={"text": title, "font": {"size": 14}}, gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#33415c"}, "steps": steps}))
    f.update_layout(height=210, margin=dict(l=20, r=20, t=40, b=10), paper_bgcolor="rgba(0,0,0,0)")
    return f


# ------------------------------------------------------------------ sidebar
st.sidebar.title("🛰️ RISE")
st.sidebar.caption("Risk Intelligence Signal Engine")
page = st.sidebar.radio("View", ["Portfolio", "Project scorecard", "Mitigation actions", "Trends", "Model & validation", "Data & coverage"])
pid = st.sidebar.selectbox("Project", PR.project_id, format_func=lambda p: f"{p} · {names[p]}") if page != "Portfolio" else None
if pid:
    sp = SC[SC.project_id == pid].sort_values("sprint_no")
    default = len(sp) - 1
    sel = st.sidebar.select_slider("As of sprint", options=sp.sprint_no.tolist(), value=sp.sprint_no.iloc[-1], format_func=lambda n: sp[sp.sprint_no == n].sprint_id.iloc[0])
    cur = sp[sp.sprint_no == sel].iloc[0]
    st.sidebar.caption("Everything on screen is computed only from data available up to this sprint.")


# ------------------------------------------------------------------ pages
def page_portfolio():
    st.title("Portfolio early-warning view")
    st.caption("Each project's latest sprint: health score, probability the next sprint turns Red, and the single most valuable action.")
    latest = SC.sort_values("sprint_no").groupby("project_id").tail(1)
    cols = st.columns(len(latest))
    for c, (_, r) in zip(cols, latest.iterrows()):
        with c:
            st.markdown(f'<div class="card"><b>{r.project_id} · {names[r.project_id]}</b><br><span class="big">{r.health_score:.0f}</span> {pill(r.health_rag, r.health_rag)}'
                        f'<div class="muted">at {r.sprint_id}</div><hr style="margin:8px 0"><b>{r.risk_pct:.0f}%</b> next-sprint Red risk {pill(r.risk_band, BAND[r.risk_band])}</div>', unsafe_allow_html=True)
    st.subheader("Health score by sprint")
    f = go.Figure()
    for p in PR.project_id:
        d = SC[SC.project_id == p].sort_values("sprint_no")
        f.add_trace(go.Scatter(x=d.sprint_no, y=d.health_score, name=f"{p} {names[p]}", mode="lines+markers"))
    f.add_hrect(y0=0, y1=55, fillcolor="#d64545", opacity=.07, line_width=0); f.add_hrect(y0=55, y1=75, fillcolor="#e0a100", opacity=.07, line_width=0); f.add_hrect(y0=75, y1=100, fillcolor="#2e9e5b", opacity=.07, line_width=0)
    f.update_layout(height=380, xaxis_title="Sprint", yaxis_title="Health score (0-100)", yaxis_range=[0, 100], margin=dict(t=10))
    st.plotly_chart(f, use_container_width=True)
    st.subheader("What to do first")
    top = RC[RC.priority == 1].merge(latest[["project_id", "sprint_no"]], on=["project_id", "sprint_no"])
    t = top[["project_id", "sprint_id", "dimension", "metric_name", "action", "owner", "horizon", "expected_health_gain"]].rename(columns={"expected_health_gain": "health gain (pts)"})
    st.dataframe(t, hide_index=True, use_container_width=True)


def page_scorecard():
    st.title(f"{pid} · {full[pid]}")
    st.caption(f"Scorecard as of {cur.sprint_id} ({cur.start} to {cur.end}) · PMO's own label that sprint: **{cur.label_rag}**")
    a, b, c = st.columns([1, 1, 2])
    a.plotly_chart(gauge(cur.health_score, "Overall health score"), use_container_width=True)
    b.plotly_chart(gauge(cur.risk_pct, "Next-sprint Red risk", False, "%"), use_container_width=True)
    c.markdown(f'<div class="card">{pill(cur.health_rag, cur.health_rag)} {pill("Risk " + cur.risk_band, BAND[cur.risk_band])} '
               f'{pill("RED NOW" if cur.health_rag == "Red" else "EARLY WARNING", "Red") if cur.early_warning else ""}<p style="margin-top:10px">{cur.narrative}</p></div>', unsafe_allow_html=True)

    st.subheader("Risk by aspect")
    cols = st.columns(5)
    for col, d in zip(cols, DIMENSIONS):
        sc, rk, cov = cur[f"{d}__score"], cur[f"{d}__risk"], cur[f"{d}__coverage"]
        rag = "n/a" if pd.isna(sc) else ("Green" if sc >= 75 else "Amber" if sc >= 55 else "Red")
        col.markdown(f'<div class="card"><b>{d}</b><br><span class="big">{"n/a" if pd.isna(rk) else f"{rk:.0f}%"}</span><div class="muted">risk</div>'
                     f'{pill(f"health {sc:.0f}" if pd.notna(sc) else "no data", rag)}<div class="muted">{cov * 100:.0f}% of metrics measured</div></div>', unsafe_allow_html=True)

    st.subheader("Drivers, evidence and drill-through")
    ms = MS[(MS.project_id == pid) & (MS.sprint_no == sel)].copy()
    ms["measured"] = ms.measured.astype(bool); ms["worsening"] = ms.worsening.astype(bool)
    for d in DIMENSIONS:
        m = ms[ms.dimension == d]
        sc = cur[f"{d}__score"]
        label = f"{d} · " + ("no data" if pd.isna(sc) else f"health {sc:.0f} · risk {cur[f'{d}__risk']:.0f}%")
        with st.expander(label, expanded=bool(pd.notna(sc) and sc < 75)):
            st.write(cur[f"{d}__summary"])
            show = m.assign(Value=[fmt(v, u) for v, u in zip(m.value, m.unit)], Target=m.target, Warning=m.warning, Critical=m.critical, Score=m.score.round(0),
                            Share=(m.share_of_dimension_shortfall * 100).round(0), Trend=np.where(m.worsening, "worsening", ""))
            st.dataframe(show[["name", "Value", "Target", "Warning", "Critical", "Score", "status", "Share", "Trend", "threshold_source"]].rename(columns={"name": "Metric", "status": "Status", "Share": "% of dim. shortfall", "threshold_source": "Thresholds"}),
                         hide_index=True, use_container_width=True)
            measured = m[m.measured]
            if len(measured):
                pick = st.selectbox("Drill into a metric", measured.sort_values("score").metric_id, format_func=lambda x: m[m.metric_id == x].name.iloc[0], key=f"dr_{d}")
                drill(pick, m[m.metric_id == pick].iloc[0])


def drill(metric_id, row):
    h = MS[(MS.project_id == pid) & (MS.metric_id == metric_id) & (MS.sprint_no <= sel)].sort_values("sprint_no")
    f = go.Figure(go.Scatter(x=h.sprint_no, y=h.value, mode="lines+markers", name=row["name"]))
    for k, col in (("target", "#2e9e5b"), ("warning", "#e0a100"), ("critical", "#d64545")):
        f.add_hline(y=row[k], line_dash="dot", line_color=col, annotation_text=k)
    f.update_layout(height=260, margin=dict(t=10, b=10), yaxis_title=row["unit"], xaxis_title="Sprint")
    c1, c2 = st.columns([3, 2])
    c1.plotly_chart(f, use_container_width=True)
    c2.markdown(f"**How it is measured**  \n{row['source'] or 'n/a'}")
    ev = q(f"select record, sprint_id from evidence where project_id='{pid}' and metric_id='{metric_id}'")
    if len(ev):
        ev["n"] = ev.sprint_id.map(sprint_no)
        rows = ev[ev.n == sel] if (ev.n == sel).any() else ev[ev.n <= sel].tail(15)
        df = pd.DataFrame([json.loads(r) for r in rows.record])
        st.markdown(f"**Underlying records** ({len(df)} shown for this sprint)")
        st.dataframe(df, hide_index=True, use_container_width=True)
    else:
        st.info("No record-level evidence stored for this metric.")


def page_mitigation():
    st.title("Mitigation actions")
    st.caption(f"{pid} as of {cur.sprint_id}: ranked by how much each driver contributes to the shortfall, weighted by the dimension's share of the health score.")
    r = RC[(RC.project_id == pid) & (RC.sprint_no == sel)].sort_values("priority")
    if r.empty:
        st.success("No metric is below the Green line, so there are no actions to recommend."); return
    for _, x in r.iterrows():
        with st.container(border=True):
            st.markdown(f"### {x.priority}. {x.action}")
            st.markdown(f"{pill(x.dimension, x.status)} {pill(x.metric_name, x.status)} &nbsp; **Owner:** {x.owner} · **Effort:** {x.effort} · **When:** {x.horizon} · **Expected health gain:** +{x.expected_health_gain} pts", unsafe_allow_html=True)
            st.write("**Why:** " + x.rationale)
            alts = json.loads(x.alternatives)
            if alts:
                st.write("**Alternative:** " + " | ".join(alts))
            ev = json.loads(x.evidence_rows)
            with st.expander("Evidence"):
                st.caption(f"Source: {x.evidence_source}")
                if ev:
                    st.dataframe(pd.DataFrame(ev), hide_index=True, use_container_width=True)
                for dd in json.loads(x.documents):
                    st.markdown(f"> {dd['snippet']}  \n> <span class='muted'>— {dd['source']} ({dd['sprint_id']}), relevance {dd['score']}</span>", unsafe_allow_html=True)


def page_trends():
    st.title("Trends")
    d = sp[sp.sprint_no <= sel]
    f = go.Figure()
    f.add_trace(go.Scatter(x=d.sprint_no, y=d.health_score, name="Health score", line=dict(width=4)))
    f.add_trace(go.Scatter(x=d.sprint_no, y=d.risk_pct, name="Next-sprint Red risk %", yaxis="y2", line=dict(dash="dash")))
    red = d[d.label_rag == "Red"]
    f.add_trace(go.Scatter(x=red.sprint_no, y=red.health_score, mode="markers", name="PMO label Red", marker=dict(color="#d64545", size=12, symbol="x")))
    f.update_layout(height=380, yaxis=dict(title="Health", range=[0, 100]), yaxis2=dict(title="Risk %", overlaying="y", side="right", range=[0, 100]), xaxis_title="Sprint", margin=dict(t=10))
    st.plotly_chart(f, use_container_width=True)
    g = go.Figure()
    for dim in DIMENSIONS:
        g.add_trace(go.Scatter(x=d.sprint_no, y=d[f"{dim}__score"], name=dim, mode="lines+markers"))
    g.update_layout(height=340, yaxis=dict(title="Dimension health", range=[0, 100]), xaxis_title="Sprint", margin=dict(t=10))
    st.plotly_chart(g, use_container_width=True)
    r = go.Figure()
    for dim in DIMENSIONS:
        r.add_trace(go.Scatter(x=d.sprint_no, y=d[f"{dim}__risk"], name=dim))
    r.update_layout(height=300, yaxis_title="Risk % by aspect", xaxis_title="Sprint", margin=dict(t=10))
    st.plotly_chart(r, use_container_width=True)


def page_model():
    st.title("Model & validation")
    mm = q("select * from model_metrics").set_index("key").value.map(json.loads)
    a, b, c, d = st.columns(4)
    a.metric("Out-of-fold AUC (model)", f"{mm['auc_model']:.2f}"); b.metric("AUC, health score alone", f"{mm['auc_health_score_only']:.2f}")
    c.metric("Red onsets flagged ahead", f"{mm['onsets_flagged']} of {mm['onsets']}"); d.metric("False-alarm rate", f"{mm['false_alarm_rate'] * 100:.0f}%")
    st.info("Validation is leave-one-project-out: every score shown was produced by a model that never saw that project. "
            f"{mm['n_rows']} labelled sprint transitions, {mm['n_red_next']} followed by a Red sprint. Two of five projects (P3, P5) have no Red sprint, so AUC is pooled. "
            "Treat the probabilities as directional: five projects is a small training set.")
    st.write("**Per-project AUC:** " + ", ".join(f"{k}: {'n/a (no Red)' if v is None else f'{v:.2f}'}" for k, v in mm["auc_by_project"].items()))
    co = q("select * from model_coefs").sort_values("coefficient")
    co = co[co.coefficient > 1e-6]
    f = go.Figure(go.Bar(x=co.coefficient, y=co.feature.str.replace("short__", "shortfall: ").str.replace("trend__", "trend: "), orientation="h"))
    f.update_layout(height=max(300, 24 * len(co)), margin=dict(t=10), xaxis_title="Weight in the risk model (standardised, non-negative)")
    st.plotly_chart(f, use_container_width=True)
    ev = q("select * from model_oof")
    ev = ev[ev.project_id == pid] if pid else ev
    if pid:
        g = go.Figure([go.Scatter(x=ev.sprint_no, y=ev.risk * 100, name="Out-of-fold risk %"), go.Scatter(x=ev[ev.label == "Red"].sprint_no, y=ev[ev.label == "Red"].risk * 100, mode="markers", name="Sprint was Red", marker=dict(color="#d64545", size=11))])
        g.update_layout(height=300, margin=dict(t=10), xaxis_title="Sprint", yaxis_title="Predicted risk of Red next sprint (%)")
        st.plotly_chart(g, use_container_width=True)
    st.write("**Red onsets in the history and how early RISE flagged them**")
    st.dataframe(q("select * from model_onsets"), hide_index=True, use_container_width=True)


def page_data():
    st.title("Data & coverage")
    st.caption("What each project actually provides. Missing metrics stay blank; proxies are labelled. RISE never fabricates data.")
    pivot = MS.groupby(["project_id", "metric_id"]).measured.mean().unstack(0).fillna(0)
    f = go.Figure(go.Heatmap(z=pivot.values, x=pivot.columns, y=pivot.index, colorscale=[[0, "#f3c7c7"], [1, "#2e9e5b"]], zmin=0, zmax=1, colorbar=dict(title="share of sprints")))
    f.update_layout(height=560, margin=dict(t=10))
    st.plotly_chart(f, use_container_width=True)
    if pid:
        st.subheader(f"{pid} · derivation notes")
        for n in q(f"select note from data_notes where project_id='{pid}'").note:
            st.markdown(f"- {n}")
        st.subheader("Metric derivations")
        st.dataframe(q(f"select metric_id, source from metric_sources where project_id='{pid}'"), hide_index=True, use_container_width=True)
        st.subheader("Source files")
        st.dataframe(q(f"select file, type, kb from file_catalog where project_id='{pid}'"), hide_index=True, use_container_width=True)
    st.subheader("Search the project documents (knowledge base)")
    query = st.text_input("Ask about the project, e.g. 'why was the release delayed' or 'attrition'")
    if query and pid:
        kb = get_kb()
        for h in kb.search(pid, query, sel if pid else 999, k=5):
            st.markdown(f"> {h['snippet']}  \n> <span class='muted'>— {h['source']} ({h['sprint_id']}), relevance {h['score']}</span>", unsafe_allow_html=True)


@st.cache_resource
def get_kb():
    return KnowledgeBase(q("select * from docs"))


{"Portfolio": page_portfolio, "Project scorecard": page_scorecard, "Mitigation actions": page_mitigation, "Trends": page_trends,
 "Model & validation": page_model, "Data & coverage": page_data}[page]()
