"""Adapter for Project 1 (FinFlow): 30+ separate Excel workbooks (one entity per file, S01..S24 sprint ids)."""
from __future__ import annotations
import numpy as np
import pandas as pd

from ..common import Bundle, Loader, run_rate_ratio, norm_rag, calibrate_thresholds


def build(project_id, code, name, folder) -> Bundle:
    L = Loader(folder)
    X = lambda f: L.table(f + ".xlsx")
    notes, evidence, sources, docs = [], {}, {}, []

    sp = X("sprints").sort_values("sprint_number").reset_index(drop=True)
    S = sp[["sprint_id", "start_date", "end_date"]].rename(columns={"start_date": "start", "end_date": "end"}).set_index("sprint_id")
    S["start"], S["end"] = pd.to_datetime(S["start"]), pd.to_datetime(S["end"])
    planned, done = sp.set_index("sprint_id").planned_story_points, sp.set_index("sprint_id").completed_story_points

    # label: weekly project health risk_label  (Low->Green, Medium->Amber, High/Critical->Red)
    wh = X("weekly_project_health").set_index("sprint_id")
    S["label_rag"] = wh.risk_label.map(norm_rag)
    S["label_driver"] = wh.risk_label + " (risk score " + wh.risk_score.round(1).astype(str) + ")"

    # ---- PROJECT
    S["story_completion_pct"] = done / planned * 100
    S["velocity_vs_runrate_pct"] = run_rate_ratio(done.reindex(S.index)).values
    evidence["story_completion_pct"] = evidence["velocity_vs_runrate_pct"] = sp
    sources["story_completion_pct"] = sources["velocity_vs_runrate_pct"] = "sprints.xlsx: completed vs planned story points"

    cr = X("customer_change_requests")
    appr = cr[cr.decision.astype(str).str.lower() == "approved"].groupby("sprint_id").estimated_story_points.sum().reindex(S.index).fillna(0)
    S["scope_change_pct"] = appr / planned * 100
    evidence["scope_change_pct"] = cr
    sources["scope_change_pct"] = "customer_change_requests.xlsx: story points of APPROVED change requests / planned points"

    cum_gap = (planned.cumsum() - done.cumsum()).clip(lower=0)
    S["schedule_variance_days"] = cum_gap / planned.mean() * 14
    ev = pd.DataFrame({"planned_pts": planned, "completed_pts": done, "cum_planned": planned.cumsum(), "cum_completed": done.cumsum(), "cum_shortfall_pts": cum_gap}).reset_index()
    evidence["schedule_variance_days"] = ev
    sources["schedule_variance_days"] = "DERIVED (earned schedule): cumulative planned - cumulative completed points, converted to days at the average planned velocity (no baseline milestone dates in this dataset)"
    notes.append("Schedule variance is derived from cumulative planned vs completed points (no milestone baseline/actual dates in the data).")

    ac = X("actual_costs").set_index("sprint_id")
    S["budget_variance_pct"] = (ac.actual_cost_inr.cumsum() - ac.planned_cost_inr.cumsum()) / ac.planned_cost_inr.cumsum() * 100
    evidence["budget_variance_pct"] = ac.reset_index()
    sources["budget_variance_pct"] = "actual_costs.xlsx: cumulative actual vs cumulative planned cost (INR)"

    # ---- DEVELOPMENT
    cq = X("code_quality_metrics").set_index("sprint_id")
    S["code_issue_density"] = cq.static_analysis_issues_per_kloc
    S["test_coverage_pct"] = cq.code_coverage_pct
    evidence["code_issue_density"] = evidence["test_coverage_pct"] = cq.reset_index()
    sources["code_issue_density"] = "code_quality_metrics.xlsx: static_analysis_issues_per_kloc"
    sources["test_coverage_pct"] = "code_quality_metrics.xlsx: code_coverage_pct"
    td = X("technical_debt").set_index("sprint_id")
    tasks = X("development_tasks")
    hrs = tasks.groupby("sprint_id").actual_hours.sum().reindex(S.index).fillna(0).cumsum()
    S["tech_debt_ratio_pct"] = td.technical_debt_hours / hrs.replace(0, np.nan) * 100
    evidence["tech_debt_ratio_pct"] = td.reset_index()
    sources["tech_debt_ratio_pct"] = "technical_debt.xlsx hours / cumulative actual task hours (development_tasks.xlsx)"
    notes.append("No commit or pull-request data in this dataset: commit frequency and PR trends are not measurable.")

    # ---- QUALITY
    dl = X("defect_log")
    n = dl.groupby("sprint_id").size().reindex(S.index).fillna(0)
    S["defect_density_per_100sp"] = n / done * 100
    late = dl[dl.found_environment.isin(["UAT", "Production"])].groupby("sprint_id").size().reindex(S.index).fillna(0).cumsum()
    allc = n.cumsum()
    S["defect_leakage_pct"] = np.where(allc >= 5, late / allc.replace(0, np.nan) * 100, np.nan)
    evidence["defect_density_per_100sp"] = evidence["defect_leakage_pct"] = dl
    sources["defect_density_per_100sp"] = "defect_log.xlsx defects per sprint / completed points x 100"
    sources["defect_leakage_pct"] = "defect_log.xlsx: cumulative UAT+Production defects / all defects"
    tc = X("test_cases")
    evidence["automation_coverage_pct"] = tc
    notes.append("Test cases carry no automation flag: automation coverage is not measurable.")

    # ---- RESOURCE
    S["team_utilization_pct"] = planned / sp.set_index("sprint_id").team_capacity_points * 100
    evidence["team_utilization_pct"] = sp[["sprint_id", "planned_story_points", "team_capacity_points", "completed_story_points"]]
    sources["team_utilization_pct"] = "PROXY: planned story points / team capacity points (sprints.xlsx); no hour-level timesheet in this dataset"
    notes.append("Utilization is a load proxy (planned points / capacity points); no timesheets.")
    S["attrition_rate_pct"] = 0.0
    tm = X("team_members")
    evidence["attrition_rate_pct"] = tm
    sources["attrition_rate_pct"] = "team_members.xlsx: planned_exit_date (none recorded -> 0 exits)"
    ta = X("team_allocation")
    ta["w"] = ta.allocation_pct / 100
    avail = ta.groupby("sprint_id").apply(lambda d: np.average(d.effective_capacity_pct, weights=d.w), include_groups=False)
    S["resource_availability_pct"] = avail.reindex(S.index)
    evidence["resource_availability_pct"] = ta
    sources["resource_availability_pct"] = "team_allocation.xlsx: allocation-weighted effective_capacity_pct (after absences)"

    # ---- COMMUNICATION
    re_ = X("risk_events")
    iss = X("issue_log")
    w = re_.severity.map({"Critical": 4, "High": 3, "Medium": 2, "Low": 1}).fillna(1)
    ev1 = w.groupby(re_.sprint_id).sum()
    crit = iss[(iss.priority == "Critical") & (iss.age_days > 10)].groupby("sprint_id").size()
    S["escalation_score"] = ev1.reindex(S.index).fillna(0) + crit.reindex(S.index).fillna(0)
    evidence["escalation_score"] = pd.concat([re_.assign(_source="risk_events"), iss[(iss.priority == "Critical") & (iss.age_days > 10)].assign(_source="issue_log (Critical, >10 days)")], ignore_index=True)
    sources["escalation_score"] = "PROXY: risk_events severity weights + Critical issues older than 10 days (no escalation register in this dataset)"
    fb = X("stakeholder_feedback")
    fb["w"] = fb.satisfaction_1_5.map({1: 4, 2: 3, 3: 1}).fillna(0)
    S["complaint_score"] = fb.groupby("sprint_id").w.sum().reindex(S.index).fillna(0)
    evidence["complaint_score"] = fb
    sources["complaint_score"] = "stakeholder_feedback.xlsx: satisfaction 1 -> 4, 2 -> 3, 3 -> 1 per sprint (no complaint log)"
    notes.append("Collaboration data (meetings, chat, wiki) absent: collaboration index not measurable.")

    # ---- documents for the RAG layer
    sr = X("project_status_reports")
    for _, r in sr.iterrows():
        docs.append(dict(project_id=project_id, source="project_status_reports", sprint_id=r.sprint_id, title=f"Status {r.sprint_id}", text=f"{r.sprint_id} status {r.overall_status}. {r.summary} Management action: {r.management_action}"))
    rr = X("risk_register")
    for _, r in rr.iterrows():
        docs.append(dict(project_id=project_id, source="risk_register", sprint_id=r.sprint_id, title=r.risk_id, text=f"Risk {r.risk_id} ({r.risk_category}, score {r.risk_score}, {r.status}): {r.risk_description}"))
    for _, r in re_.iterrows():
        docs.append(dict(project_id=project_id, source="risk_events", sprint_id=r.sprint_id, title=r.risk_event_id, text=f"Risk event {r.event_type} severity {r.severity}, impact area {r.impact_area} on {str(r.event_date)[:10]}"))
    for _, r in fb[fb.satisfaction_1_5 <= 3].iterrows():
        docs.append(dict(project_id=project_id, source="stakeholder_feedback", sprint_id=r.sprint_id, title=r.feedback_id, text=f"{r.stakeholder_type} feedback on {r.topic}: satisfaction {r.satisfaction_1_5}/5, {r.sentiment}. Suggested: {r.recommended_action}"))

    pm = X("project_metadata").iloc[0]
    master = dict(project_id=project_id, code=code, name=name, project_name=f"{pm.project_name} - {pm.domain}", client="(internal product)", methodology=pm.methodology,
                  product=pm.project_type, start=str(pd.to_datetime(pm.start_date).date()), planned_end=str(pd.to_datetime(pm.planned_end_date).date()), actual_end="",
                  planned_sprints=int(pm.number_of_sprints), status="Completed (24 sprints)", thresholds={}, layout="30 Excel workbooks (S01-S24)")
    b = Bundle(project_id=project_id, master=master, sprints=S.reset_index(), evidence=evidence, sources=sources, docs=docs, notes=notes)
    for p in L.folder.glob("*.xlsx"):
        b.raw_tables[p.stem] = L.table(p.name)
    th = calibrate_thresholds(S["defect_density_per_100sp"])
    if th:
        master["thresholds"]["defect_density_per_100sp"] = th
        master["calibration"] = {"defect_density_per_100sp": "No SLA in dataset; thresholds calibrated to the project's own first third of sprints (target = median, warning = 1.5x, critical = 2.5x)."}
    return b.finalize()
