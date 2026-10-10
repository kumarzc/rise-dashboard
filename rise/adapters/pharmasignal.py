"""Adapter for Project 2 (PharmaSignal): CSV + Excel + Word + text files, 30 sprints."""
from __future__ import annotations
import re
import numpy as np
import pandas as pd

from ..common import (Bundle, Loader, assign_sprint, run_rate_ratio, norm_rag, calibrate_thresholds, milestone_slip_asof, docx_text)

NEG = ["concern", "unhappy", "escalat", "delay", "late", "wrong", "incorrect", "hallucinat", "reject", "fail", "below threshold",
       "not accept", "blocked", "no action", "dispute", "overrun", "risk", "resist", "poor", "missed"]


def build(project_id, code, name, folder) -> Bundle:
    L = Loader(folder)
    P = "PharmaSignal_"
    notes, evidence, sources, docs = [], {}, {}, []

    m = L.table(P + "Sprint_Metrics.csv").sort_values("Sprint").reset_index(drop=True)
    m["start"], m["end"] = pd.to_datetime(m.Sprint_Start), pd.to_datetime(m.Sprint_End)
    S = pd.DataFrame({"sprint_id": "S" + m.Sprint.astype(int).astype(str).str.zfill(2), "start": m.start, "end": m.end}).set_index("sprint_id")
    mm = m.set_index(S.index)
    sid, starts = S.index.to_series().reset_index(drop=True), S["start"].reset_index(drop=True)
    S["label_rag"] = mm.RAG_Status.map(norm_rag)

    # ---- PROJECT
    S["story_completion_pct"] = mm.Completed_Points / mm.Committed_Points * 100
    S["velocity_vs_runrate_pct"] = run_rate_ratio(mm.Completed_Points).values
    evidence["story_completion_pct"] = evidence["velocity_vs_runrate_pct"] = m[["Sprint", "Committed_Points", "Completed_Points", "Say_Do_Ratio", "RAG_Status"]]
    sources["story_completion_pct"] = sources["velocity_vs_runrate_pct"] = "PharmaSignal_Sprint_Metrics.csv: Completed vs Committed points"

    us = L.table(P + "Requirements_UserStories.xlsx" if False else P + "Requirements_UserStories.xlsx", "User_Stories")
    added = us[us.Scope_Source.astype(str).str.startswith("Added")].copy()
    cr = pd.read_excel(L.path(P + "Budget_CostSheet.xlsx"), sheet_name="Change_Requests")
    cr["Approved_On"] = pd.to_datetime(cr.Approved_On)
    cr["sprint_id"] = assign_sprint(cr.Approved_On, starts, sid).values
    # CR points per sprint = points of stories "Added via CR-xx" mapped to the CR approval sprint
    crpts = {f"CR-0{i}": added[added.Scope_Source.str.contains(f"CR-0{i}")].Story_Points.sum() for i in (1, 2, 3)}
    cr["added_points"] = cr.CR_ID.map(crpts)
    sc = cr.groupby("sprint_id").added_points.sum().reindex(S.index).fillna(0)
    S["scope_change_pct"] = sc / mm.Committed_Points * 100
    evidence["scope_change_pct"] = cr
    evidence["scope_change_pct_stories"] = added
    sources["scope_change_pct"] = "Budget_CostSheet Change_Requests + Requirements 'Added via CR-xx' story points in the CR approval sprint / committed points"

    ms = pd.read_excel(L.path(P + "Project_Plan_Timeline.xlsx"), sheet_name="Milestones")
    S["schedule_variance_days"] = milestone_slip_asof(ms, S["end"], "Baseline_Date", "Actual_Date").values
    evidence["schedule_variance_days"] = ms
    sources["schedule_variance_days"] = "Project_Plan_Timeline Milestones: worst slip among milestones due at the sprint end (delivered = actual slip, overdue = days overdue so far)"

    bn = pd.read_excel(L.path(P + "Budget_CostSheet.xlsx"), sheet_name="Monthly_Labour_Burn")
    bn["mon"] = bn.Month.astype(str)
    bn["cum_var_pct"] = (bn.Cumulative_Actual_EUR - bn.Cumulative_Planned_EUR) / bn.Cumulative_Planned_EUR * 100
    vals = []
    for e in S["end"]:
        ok = bn[bn.mon <= e.strftime("%Y-%m")]
        vals.append(ok.cum_var_pct.iloc[-1] if len(ok) else np.nan)
    S["budget_variance_pct"] = vals
    evidence["budget_variance_pct"] = bn
    sources["budget_variance_pct"] = "Budget_CostSheet Monthly_Labour_Burn: cumulative actual vs planned labour (EUR) to the sprint end month"

    # ---- DEVELOPMENT
    S["commit_activity_pct"] = run_rate_ratio((mm.Commits / mm.Team_Headcount).replace(0, np.nan)).values
    evidence["commit_activity_pct"] = m[["Sprint", "Commits", "PRs_Merged", "Team_Headcount", "LOC_Added", "LOC_Total"]]
    sources["commit_activity_pct"] = "Sprint_Metrics: commits per team member vs previous-3-sprint run-rate"
    S["pr_cycle_time_hrs"] = mm.Avg_PR_Review_Hours
    evidence["pr_cycle_time_hrs"] = m[["Sprint", "PRs_Merged", "Avg_PR_Review_Hours"]]
    sources["pr_cycle_time_hrs"] = "Sprint_Metrics: Avg_PR_Review_Hours (review turnaround only; merge time not recorded)"
    S["code_issue_density"] = (mm.Code_Smells + mm.Static_Analysis_Critical_Issues) / mm.LOC_Total.replace(0, np.nan) * 1000
    evidence["code_issue_density"] = m[["Sprint", "LOC_Total", "Code_Smells", "Static_Analysis_Critical_Issues", "Build_Success_Rate_Pct"]]
    sources["code_issue_density"] = "Sprint_Metrics: (code smells + critical static-analysis issues) per KLOC"
    S["tech_debt_ratio_pct"] = mm.Tech_Debt_Days * 8 / mm.Hours_Logged.cumsum() * 100
    evidence["tech_debt_ratio_pct"] = m[["Sprint", "Tech_Debt_Days", "Hours_Logged"]]
    sources["tech_debt_ratio_pct"] = "Sprint_Metrics: Tech_Debt_Days x 8h / cumulative logged hours"

    # ---- QUALITY
    bugs = L.table(P + "BugLog.csv")
    bugs["sprint_id"] = "S" + bugs.Sprint_Raised.astype(int).astype(str).str.zfill(2)
    n = bugs.groupby("sprint_id").size().reindex(S.index).fillna(0)
    S["defect_density_per_100sp"] = n / mm.Completed_Points.replace(0, np.nan) * 100
    cum_all = n.cumsum()
    late = bugs[bugs.Environment.isin(["UAT", "Production"])].groupby("sprint_id").size().reindex(S.index).fillna(0).cumsum()
    S["defect_leakage_pct"] = np.where(cum_all >= 5, late / cum_all.replace(0, np.nan) * 100, np.nan)
    evidence["defect_density_per_100sp"] = evidence["defect_leakage_pct"] = bugs
    sources["defect_density_per_100sp"] = "BugLog.csv defects raised per sprint / completed points x 100"
    sources["defect_leakage_pct"] = "BugLog.csv cumulative UAT+Production defects / all defects"
    S["test_coverage_pct"] = mm.Unit_Test_Coverage_Pct
    evidence["test_coverage_pct"] = m[["Sprint", "Unit_Test_Coverage_Pct", "Build_Success_Rate_Pct", "Nightly_Pipeline_Success_Pct"]]
    sources["test_coverage_pct"] = "Sprint_Metrics: Unit_Test_Coverage_Pct"
    notes.append("No automation flag on tests: automation coverage not measurable.")

    # ---- RESOURCE
    ts = L.table(P + "Timesheet.csv")
    S["team_utilization_pct"] = mm.Hours_Logged / (mm.Team_Headcount * 80) * 100
    evidence["team_utilization_pct"] = ts.groupby("Sprint").agg(hours=("Hours", "sum"), people=("Employee_ID", "nunique")).reset_index().assign(sprint_id=lambda d: "S" + d.Sprint.astype(str).str.zfill(2))
    sources["team_utilization_pct"] = "Sprint_Metrics Hours_Logged / (Team_Headcount x 80h)"
    S["resource_availability_pct"] = (mm.Hours_Logged / (mm.Team_Headcount.cummax() * 80) * 100).clip(upper=100)
    evidence["resource_availability_pct"] = evidence["team_utilization_pct"]
    sources["resource_availability_pct"] = "Hours_Logged / (peak headcount to date x 80h): captures vacancies and leave"
    notes_txt = L.text(P + "Meeting_Notes.txt")
    entries = []
    for mt in re.finditer(r"^\[(\d{4}-\d{2}-\d{2})\] ([^\n]+)\n(.*?)(?=^\[\d{4}-\d{2}-\d{2}\] |\Z)", notes_txt, flags=re.S | re.M):
        entries.append(dict(date=pd.to_datetime(mt.group(1)), kind=mt.group(2).strip(), text=mt.group(3).strip()))
    en = pd.DataFrame(entries)
    en["sprint_id"] = assign_sprint(en.date, starts, sid).values
    res = en[en.text.str.contains("resign", case=False) | en.kind.str.contains("RESIGN", case=False)].copy()
    res["sprint_id"] = assign_sprint(res.date, starts, sid).values
    exits = res.groupby("sprint_id").size().reindex(S.index).fillna(0).cumsum()
    t0 = S["start"].iloc[0]
    S["attrition_rate_pct"] = [exits.loc[i] / max(mm.Team_Headcount.loc[i], 1) / (max((S.loc[i, "end"] - t0).days, 14) / 365) * 100 for i in S.index]
    evidence["attrition_rate_pct"] = res
    sources["attrition_rate_pct"] = "Meeting_Notes: resignation entries (1 lead ML engineer) / headcount, annualised"
    notes.append("Skill-gap and collaboration data are not in this dataset (not measurable).")

    # ---- COMMUNICATION  (mined from narrative meeting notes: weaker evidence, flagged)
    st = en[en.kind.str.contains("STEERING")].copy(); st["w"] = 2
    es = en[en.text.str.contains("escalat", case=False) & ~en.kind.str.contains("STEERING")].copy(); es["w"] = 1
    ee = pd.concat([st, es])
    S["escalation_score"] = ee.groupby("sprint_id").w.sum().reindex(S.index).fillna(0)
    evidence["escalation_score"] = ee
    sources["escalation_score"] = "TEXT-MINED from Meeting_Notes.txt: steering committees (2) + entries mentioning 'escalat' (1)"
    cl = en[en.kind.str.contains("CLIENT|UAT|STEERING|REVIEW", regex=True)].copy()
    cl["hits"] = cl.text.str.lower().apply(lambda t: sum(k in t for k in NEG))
    cl["w"] = cl.hits.clip(upper=3)
    S["complaint_score"] = cl.groupby("sprint_id").w.sum().reindex(S.index).fillna(0).clip(upper=6)
    evidence["complaint_score"] = cl
    sources["complaint_score"] = "TEXT-MINED from client-facing entries of Meeting_Notes.txt: negative-sentiment keyword hits (max 3 per meeting)"
    notes.append("Escalations and complaints are text-mined from meeting notes (no register): treat as indicative.")

    # ---- documents (RAG)
    last = S.index[-1]
    for _, r in en.iterrows():
        docs.append(dict(project_id=project_id, source="Meeting Notes", sprint_id=r.sprint_id, title=f"{r.kind} {r.date.date()}", text=f"[{r.date.date()}] {r.kind}. {r.text}"))
    sd = docx_text(L.path(P + "Sprint_Status_Reports.docx"))
    for blk in re.split(r"(?=^Sprint \d+: )", sd, flags=re.M):
        mt = re.match(r"Sprint (\d+): ", blk)
        if mt:
            docs.append(dict(project_id=project_id, source="Sprint Status Report", sprint_id="S" + mt.group(1).zfill(2), title=f"Sprint {mt.group(1)} status", text=" ".join(blk.split())))
    rr = pd.read_excel(L.path(P + "Risk_Register.xlsx"))
    rr["sprint_id"] = "S" + rr.Sprint_Raised.astype(int).astype(str).str.zfill(2)
    for _, r in rr.iterrows():
        docs.append(dict(project_id=project_id, source="Risk Register", sprint_id=r.sprint_id, title=r.Risk_ID, text=f"Risk {r.Risk_ID} ({r.Category}, {r.Rating}, score {r.Risk_Score}): {r.Risk_Description} Mitigation: {r.Mitigation}"))
    for _, r in cr.iterrows():
        docs.append(dict(project_id=project_id, source="Change Requests", sprint_id=r.sprint_id, title=r.CR_ID, text=f"{r.CR_ID} approved {str(r.Approved_On)[:10]}: {r.Description}. Value EUR {r.Approved_Value_EUR:,.0f}. Schedule impact {r.Schedule_Impact}."))
    docs.append(dict(project_id=project_id, source="Project Overview", sprint_id="S01", title="Project overview", text=" ".join(L.text(P + "Project_Overview.docx").split())[:4000]))
    docs.append(dict(project_id=project_id, source="Backstory (hindsight)", sprint_id=last, title="Backstory and root causes", text=" ".join(L.text(P + "README_Backstory.txt").split())))

    master = dict(project_id=project_id, code=code, name=name, project_name="PharmaSignal - competitor launch early-warning platform", client="Jorvik Pharma AG (fictional)",
                  methodology="Scrum, 2-week sprints", product="AI/ML data platform + web app", start="2025-01-06", planned_end="2025-12-05", actual_end="2026-02-27",
                  planned_sprints=24, status="Closed: 12 weeks late, 24.1% over budget, reduced scope",
                  thresholds={}, layout="CSV + Excel + Word + text (30 sprints)")
    th = calibrate_thresholds(S["defect_density_per_100sp"])
    if th:
        master["thresholds"]["defect_density_per_100sp"] = th
        master["calibration"] = {"defect_density_per_100sp": "No SLA in dataset; thresholds calibrated to the project's own first third of sprints (target = median, warning = 1.5x, critical = 2.5x)."}
    b = Bundle(project_id=project_id, master=master, sprints=S.reset_index(), evidence=evidence, sources=sources, docs=docs, notes=notes)
    for p in L.folder.glob("*.csv"):
        b.raw_tables[p.stem] = L.table(p.name)
    return b.finalize()
