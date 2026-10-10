"""Adapter for Project 3 (Kaitiaki): Markdown + CSV artifacts, 7 of 13 sprints delivered at the data cut-off.

This dataset is thin by design (a single status snapshot per source), so several metrics are measured only for the latest
sprint or not at all. Nothing is invented: gaps stay NaN and are listed in `notes`."""
from __future__ import annotations
import re
from pathlib import Path
import numpy as np
import pandas as pd

from ..common import Bundle, Loader, md_tables, norm_rag, num

MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
YEAR = 2026


def _date(txt: str):
    """First 'D Month [YYYY]' date found in text."""
    m = re.search(r"(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s*(\d{4})?", txt)
    if not m:
        return pd.NaT
    return pd.Timestamp(int(m.group(3) or YEAR), MONTHS[m.group(2).lower()], int(m.group(1)))


def build(project_id, code, name, folder) -> Bundle:
    L = Loader(folder)
    notes, evidence, sources, docs = [], {}, {}, []

    # ---- sprint calendar (2-week sprints from 8 Jun 2026; sprint 7 is in flight at the data cut-off)
    n_sprints = 7
    starts = [pd.Timestamp("2026-06-08") + pd.Timedelta(days=14 * i) for i in range(n_sprints)]
    ends = [s + pd.Timedelta(days=11) for s in starts]
    sid = [f"S{i + 1}" for i in range(n_sprints)]
    S = pd.DataFrame({"sprint_id": sid, "start": starts, "end": ends}).set_index("sprint_id")

    def sprint_of(d):
        if pd.isna(d):
            return None
        k = sum(1 for s in starts if s <= d) - 1
        return sid[min(max(k, 0), n_sprints - 1)]

    # ---- label + weekly RAG evidence (overall RAG in the last reported week of each sprint)
    rag_txt = L.text("tracking/rag_status.md")
    weekly = None
    for t in md_tables(rag_txt):
        if "Week ending" in list(t.columns)[0]:
            weekly = t
    if weekly is not None:
        weekly = weekly.copy()
        weekly["date"] = weekly.iloc[:, 0].map(lambda x: _date(re.sub(r"[*]", "", str(x))))
        for c in weekly.columns[1:6]:
            weekly[c] = weekly[c].map(lambda x: norm_rag(re.sub(r"[*]", "", str(x))))
        weekly["sprint_id"] = weekly["date"].map(sprint_of)
        last = weekly.dropna(subset=["sprint_id"]).groupby("sprint_id").tail(1).set_index("sprint_id")
        S["label_rag"] = last.iloc[:, 1].reindex(S.index)
        S["pmo_sprint_health"] = S["label_rag"]
        evidence["velocity_vs_runrate_pct"] = weekly.drop(columns=["date"])
        sources["label_rag"] = "tracking/rag_status.md weekly trend table: overall RAG in the last reported week of each sprint"
    else:
        notes.append("Weekly RAG table not found: no sprint label available.")

    # ---- PROJECT: earned vs planned progress (sprint reports "% complete" vs calendar share of 13 sprints)
    sr = None
    for t in md_tables(L.text("tracking/Kaitiaki_sprint_reports.md")):
        if "% complete (then)" in list(t.columns):
            sr = t
    if sr is not None:
        sr = sr.copy()
        sr["sprint_id"] = "S" + sr.iloc[:, 0].astype(str).str.extract(r"(\d+)")[0]
        sr["pct"] = sr["% complete (then)"].map(lambda x: num(str(x).replace("~", "")))
        pct = sr.set_index("sprint_id")["pct"].reindex(S.index)
        planned = pd.Series([(i + 1) / 13 * 100 for i in range(n_sprints)], index=S.index)
        S["velocity_vs_runrate_pct"] = pct / planned * 100
        evidence["velocity_vs_runrate_pct"] = sr[["sprint_id", "pct", "RAG", "Blockers"]].rename(columns={"pct": "pct_complete_reported"})
        sources["velocity_vs_runrate_pct"] = "Kaitiaki_sprint_reports.md: reported % complete / planned % (sprint n of 13). Earned-vs-planned progress, a proxy for velocity vs run-rate."
        notes.append("velocity_vs_runrate_pct is earned-vs-planned progress (reported % complete / calendar share of 13 sprints); no per-sprint velocity series exists.")

    # ---- PROJECT: scope change (story points created after the 17 Jul baseline / points existing at baseline)
    j = L.table("tracking/jira_dump.csv")
    j["created"] = pd.to_datetime(j["Created"]); j["pts"] = pd.to_numeric(j["Story Points"], errors="coerce").fillna(0)
    stories = j[j.Type.isin(["Story", "Task", "Bug"])].copy()
    base = stories[stories.created <= "2026-07-17"].pts.sum()
    stories["created_sprint"] = stories.created.map(sprint_of)
    added = stories[stories.created > "2026-07-17"].groupby("created_sprint").pts.sum().reindex(S.index).fillna(0)
    S["scope_change_pct"] = np.where(pd.Series(starts, index=S.index) >= pd.Timestamp("2026-07-06"), added / base * 100 if base else np.nan, np.nan)
    evidence["scope_change_pct"] = stories[stories.created > "2026-07-17"][["Key", "Summary", "Type", "Status", "Sprint", "Story Points", "Created"]].rename(columns={"Created": "created"}).assign(sprint_id=lambda d: d.created.map(lambda x: sprint_of(pd.Timestamp(x))))
    sources["scope_change_pct"] = "jira_dump.csv: points of issues created after the 17 Jul baseline (M1) in each sprint / points existing at baseline"

    # ---- PROJECT: schedule variance from milestones
    S["schedule_variance_days"] = np.nan
    for i, s in enumerate(sid):
        if i >= 2:
            S.loc[s, "schedule_variance_days"] = 0.0     # M1 (17 Jul) and M2 (28 Aug) delivered on their baseline dates
    S.loc["S7", "schedule_variance_days"] = 14.0        # nzNews UAT slips one sprint unless the Salesforce write window is granted (ESC-03)
    sources["schedule_variance_days"] = "rag_status.md milestones: M1 and M2 accepted on date (0 days); S7 = 14-day forecast slip of nzNews UAT (ESC-03)"
    notes.append("schedule_variance_days for S7 is a forecast (one-sprint slip stated in the steering ask), not an actual slip.")

    # ---- PROJECT: budget variance (cumulative personnel actual vs plan by month, from budget_tracker.md)
    bt = L.text("tracking/budget_tracker.md")
    pers = None
    for t in md_tables(bt):
        if list(t.columns)[0] == "Month":
            pers = t
            break
    if pers is not None:
        pers = pers.copy()
        pers["m"] = pers["Month"].map(lambda x: MONTHS.get(str(x)[:3].lower()))
        pers["plan"] = pers["Plan"].map(num); pers["act"] = pers.iloc[:, 2].map(num)
        pers["flag"] = pers.iloc[:, 2].astype(str).str.contains(" A")
        cum = pers[pers.flag].assign(cp=lambda d: d.plan.cumsum(), ca=lambda d: d.act.cumsum())
        cum["var"] = (cum.ca - cum.cp) / cum.cp * 100
        vv = cum.set_index("m")["var"]
        def month_for(end):
            m = end.month if end.day >= 25 else end.month - 1
            return m if m in vv.index else (m - 1 if (m - 1) in vv.index else None)
        S["budget_variance_pct"] = [vv.get(month_for(e), np.nan) if month_for(e) else np.nan for e in ends]
        evidence["budget_variance_pct"] = cum[["Month", "plan", "act", "var"]].rename(columns={"var": "cumulative_variance_pct"})
        sources["budget_variance_pct"] = "budget_tracker.md personnel table: cumulative actual vs plan (months marked A) at the latest completed month"
        notes.append("budget_variance_pct is personnel-only (the one cost line with a monthly actuals series). Total EAC is 0.2% under the NZD 500,000 envelope.")

    # ---- DEVELOPMENT / QUALITY snapshot (latest sprint only)
    q = L.text("tracking/Kaitiaki_quality_metrics.md")
    cov = re.search(r"\*\*Weighted\*\*\s*\|\s*\*\*(\d+)%", q)
    rev = re.search(r"time-to-first-review\s*\|\s*([\d.]+)\s*h", q)
    loc = re.search(r"\*\*Total\*\*\s*\|\s*\|\s*\*\*([\d,]+)\*\*", q)
    high = re.search(r"High findings open\s*\|\s*(\d+)", q)
    if cov:
        S.loc["S7", "test_coverage_pct"] = float(cov.group(1)); sources["test_coverage_pct"] = "Kaitiaki_quality_metrics.md weighted line coverage (S7 snapshot only)"
        evidence["test_coverage_pct"] = md_tables(q)[1].assign(sprint_id="S7")
    if rev:
        S.loc["S7", "pr_cycle_time_hrs"] = float(rev.group(1)); sources["pr_cycle_time_hrs"] = "Kaitiaki_quality_metrics.md median time-to-first-review (S7 snapshot; first review, not full merge cycle)"
        notes.append("pr_cycle_time_hrs is the median time to FIRST review for the last 30 days, not time-to-merge, so it understates cycle time.")
    if loc and high:
        S.loc["S7", "code_issue_density"] = float(high.group(1)) / (num(loc.group(1)) / 1000.0)
        sources["code_issue_density"] = "Kaitiaki_quality_metrics.md: open high findings / KLOC of production code (S7 snapshot)"
    notes.append("Coverage, review time and issue density exist for the last sprint only; earlier sprints stay blank rather than being back-filled.")

    # ---- QUALITY: defects from bug_tracker.csv
    bg = L.table("tracking/bug_tracker.csv")
    bg["reported"] = pd.to_datetime(bg["Date Reported"])
    bg["sprint_id"] = bg.reported.map(sprint_of)
    pts = j[j.Type.isin(["Story", "Task"]) & j.Status.isin(["Done", "In Progress", "Review"])].copy()
    pts["sp"] = pts.Sprint.astype(str).str.extract(r"(\d+)")[0].map(lambda x: f"S{x}" if pd.notna(x) else None)
    worked = pts.groupby("sp").pts.sum().reindex(S.index)
    n = bg.groupby("sprint_id").size().reindex(S.index).fillna(0)
    S["defect_density_per_100sp"] = np.where(worked > 0, n / worked * 100, np.nan)
    esc = bg[(bg.Notes.astype(str) + bg.Title.astype(str)).str.contains(r"\bUAT\b|production|live", case=False, regex=True)]
    late = esc.groupby("sprint_id").size().reindex(S.index).fillna(0).cumsum(); allc = n.cumsum()
    S["defect_leakage_pct"] = np.where(allc >= 5, late / allc.replace(0, np.nan) * 100, np.nan)
    evidence["defect_density_per_100sp"] = evidence["defect_leakage_pct"] = bg[["ID", "JIRA", "Title", "Severity", "Status", "Date Reported", "Component", "sprint_id"]]
    sources["defect_density_per_100sp"] = "bug_tracker.csv bugs reported in the sprint / story-points worked on in the sprint (jira_dump.csv) x 100"
    sources["defect_leakage_pct"] = "bug_tracker.csv: cumulative bugs whose title/notes mention UAT, live or production / all bugs (min 5 bugs)"
    notes.append("Story points per sprint exist only for sprints 3-7 (Jira 'Sprint' field), so defect density is blank for S1-S2 (discovery and design).")

    # ---- RESOURCE: timesheet
    ts = L.table("tracking/Kaitiaki_timesheet.csv")
    ts["sprint_id"] = ts.Sprint.astype(str).str.upper()
    ts["Hours"] = pd.to_numeric(ts.Hours, errors="coerce")
    weeks = ts.groupby("sprint_id").WeekEnding.nunique().reindex(S.index)
    hours = ts.groupby("sprint_id").Hours.sum().reindex(S.index)
    ppl = ts[ts.Hours > 0].groupby("sprint_id").Person.nunique().reindex(S.index)
    fte = 9.2
    S["team_utilization_pct"] = hours / (fte * 40 * weeks) * 100
    S["resource_availability_pct"] = ppl / 10 * 100
    S["attrition_rate_pct"] = 0.0
    evidence["team_utilization_pct"] = ts.groupby(["sprint_id", "Person"]).Hours.sum().reset_index()
    evidence["resource_availability_pct"] = evidence["team_utilization_pct"]
    sources["team_utilization_pct"] = "Kaitiaki_timesheet.csv hours / (9.2 FTE x 40h x weeks reported)"
    sources["resource_availability_pct"] = "Kaitiaki_timesheet.csv people logging hours / 10 rostered"
    sources["attrition_rate_pct"] = "team_roster.md: all 10 members present since 8 Jun; no departures recorded"

    # ---- COMMUNICATION: escalations log
    el = L.text("issues/escalations_log.md")
    rows = []
    for blk in re.split(r"\n## ", el)[1:]:
        title = blk.split("\n")[0]
        raised = _date(re.search(r"Date raised:\*\*\s*([^\n]+)", blk).group(1)) if re.search(r"Date raised:\*\*", blk) else pd.NaT
        closed = re.search(r"Closed\s*(\d{1,2} \w+ \d{4})", blk)
        rows.append(dict(escalation=title, raised=raised, closed=_date(closed.group(1)) if closed else pd.NaT))
    esc_df = pd.DataFrame(rows)
    if len(esc_df):
        esc_df["sprint_id"] = esc_df.raised.map(sprint_of)
        S["escalation_score"] = esc_df.groupby("sprint_id").size().reindex(S.index).fillna(0) * 2
        evidence["escalation_score"] = esc_df
        sources["escalation_score"] = "escalations_log.md: sponsor/Legal/platform escalations raised in the sprint x 2 (L2 weight)"
    notes.append("No complaint, collaboration or skill-gap data exists in this dataset: those metrics are not measurable.")
    notes.append("No commit activity, automation or tech-debt series exists in this dataset.")

    # ---- narrative documents for the RAG layer
    last = sid[-1]
    for p in sorted(Path(folder).rglob("*.md")):
        txt = p.read_text(encoding="utf-8", errors="ignore")
        rel = p.relative_to(folder).as_posix()
        m = re.search(r"retro_?s0?(\d+)", p.name, re.I)
        d = _date(re.search(r"As of:\*\*\s*([^\n]+)", txt).group(1)) if re.search(r"As of:\*\*", txt) else pd.NaT
        fd = re.search(r"(\d{4})-(\d{2})-(\d{2})", p.name)
        if fd:
            d = pd.Timestamp(fd.group(0))
        s_id = f"S{int(m.group(1))}" if m else (sprint_of(d) if pd.notna(d) else last)
        for sec in re.split(r"\n(?=## )", txt):
            sec = " ".join(sec.split())
            if len(sec) > 80:
                docs.append(dict(project_id=project_id, source=rel, sprint_id=s_id or last, title=sec[:70], text=sec[:1800]))
    rk = L.table("risks/risk_register.csv")
    for _, r in rk.iterrows():
        docs.append(dict(project_id=project_id, source="Risk register", sprint_id=last, title=r["ID"], text=f"Risk {r['ID']} ({r['Category']}, score {r['Risk Score']}, {r['Status']}): {r['Risk Description']} Mitigation: {r['Mitigation Plan']}"))
    for _, r in bg.iterrows():
        docs.append(dict(project_id=project_id, source="Bug tracker", sprint_id=r.sprint_id or last, title=r["ID"], text=f"{r['ID']} ({r['Severity']}, {r['Status']}): {r['Title']}. {r['Notes']}"))
    for _, r in esc_df.iterrows():
        docs.append(dict(project_id=project_id, source="Escalations log", sprint_id=r.sprint_id or last, title=r.escalation[:60], text=r.escalation))

    master = dict(project_id=project_id, code=code, name=name, project_name="Kaitiaki - privacy opt-out automation (agentic workflow)", client="Trident Media (fictional)",
                  methodology="Scrum, 2-week sprints", product="Agentic workflow / n8n integrations", start="2026-06-08", planned_end="2026-12-04", actual_end="",
                  planned_sprints=13, status="In flight: 7 of 13 sprints, Amber", thresholds={}, layout="Markdown + CSV (status snapshot at sprint 7)")
    b = Bundle(project_id=project_id, master=master, sprints=S.reset_index(), evidence=evidence, sources=sources, docs=docs, notes=notes)
    for k, df in (("jira_dump", j.drop(columns=["created"], errors="ignore")), ("bug_tracker", bg.drop(columns=["reported"], errors="ignore")), ("timesheet", ts), ("risk_register", rk)):
        b.raw_tables[k] = df
    return b.finalize()
