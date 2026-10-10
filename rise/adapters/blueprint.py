"""Adapter for projects delivered in the RISE Data Artifact Blueprint layout
(files named MD-xx, PRJ-xx, DEV-xx, QLT-xx, RES-xx, COM-xx). Used for Project 4 (LendFlow) and
Project 5 (ShopSphere). Files that a project does not have simply leave the matching metric empty."""
from __future__ import annotations
import re
import numpy as np
import pandas as pd

from ..common import Bundle, Loader, assign_sprint, run_rate_ratio, sev_weight, norm_rag, num

DIRS = {"MD": "00_Metadata", "PRJ": "01_Project", "DEV": "02_Development", "QLT": "03_Quality", "RES": "04_Resource", "COM": "05_Communication"}


def _find(L: Loader, artifact_id: str):
    """Return the DataFrame for an artifact id like 'PRJ-04', or None if the project does not have it."""
    d = DIRS[artifact_id.split("-")[0]]
    hits = list(L.folder.glob(f"{d}/{artifact_id}_*.csv"))
    if not hits:
        return None
    return L.table(f"{d}/{hits[0].name}")


def _thresholds(sla: pd.DataFrame | None) -> dict:
    """Parse MD-17_Targets_Thresholds_SLAs into per-metric overrides {metric_id: (target, warning, critical)}."""
    if sla is None:
        return {}
    mapping = [("story completion", "story_completion_pct"), ("scope change", "scope_change_pct"),
               ("schedule variance", "schedule_variance_days"), ("budget variance", "budget_variance_pct"),
               ("defect density", "defect_density_per_100sp"), ("defect leakage", "defect_leakage_pct"),
               ("unit test coverage", "test_coverage_pct"), ("automation coverage", "automation_coverage_pct"),
               ("attrition", "attrition_rate_pct"), ("escalation", "escalation_score")]
    out = {}
    for _, r in sla.iterrows():
        name = str(r["metric_name"]).lower()
        for key, mid in mapping:
            if key in name:
                out[mid] = (num(r["target_value"]), num(r["warning_threshold"]), num(r["critical_threshold"]))
    return out


def build(project_id, code, name, folder) -> Bundle:
    L = Loader(folder)
    g = lambda a: _find(L, a)
    notes, evidence, sources, docs = [], {}, {}, []

    master_df = g("MD-01")
    mrow = master_df.iloc[0].to_dict() if master_df is not None else {}
    sm = g("MD-07").copy()
    sm["start"] = pd.to_datetime(sm["actual_start"].fillna(sm["baseline_start"]))
    sm["end"] = pd.to_datetime(sm["actual_end"].fillna(sm["baseline_end"]))
    sm = sm.sort_values("sprint_number").reset_index(drop=True)
    sid, starts = sm["sprint_id"], sm["start"]
    S = pd.DataFrame({"sprint_id": sid, "start": sm["start"], "end": sm["end"]}).set_index("sprint_id")

    def to_sprint(df, col):
        return assign_sprint(pd.to_datetime(df[col]), starts, sid)

    # ---- label: PMO health assessment (PRJ-17), fallback sprint-master health
    h = g("PRJ-17")
    if h is not None:
        S["label_rag"] = h.set_index("period_id")["assessed_health"].map(norm_rag)
        S["label_driver"] = h.set_index("period_id")["primary_driver"]
    else:
        S["label_rag"] = sm.set_index("sprint_id")["health"].map(norm_rag)
    S["pmo_sprint_health"] = sm.set_index("sprint_id")["health"]

    # ---- PROJECT
    cl = g("PRJ-04")
    if cl is not None:
        c = cl.set_index("sprint_id")
        S["story_completion_pct"] = c.completed_points / c.committed_points * 100
        S["velocity_vs_runrate_pct"] = run_rate_ratio(c.completed_points.reindex(S.index)).values
        S["scope_change_pct"] = (c.added_mid_sprint + c.removed_mid_sprint) / c.committed_points * 100
        evidence["story_completion_pct"] = evidence["velocity_vs_runrate_pct"] = evidence["scope_change_pct"] = cl.copy()
        sources["story_completion_pct"] = sources["velocity_vs_runrate_pct"] = sources["scope_change_pct"] = "PRJ-04 Sprint Closure Report"
    S["schedule_variance_days"] = sm.set_index("sprint_id")["slip_days"].astype(float)
    ev = sm[["sprint_id", "baseline_end", "actual_end", "slip_days", "health"]].copy()
    ms = g("PRJ-08")
    if ms is not None:
        ev["_note"] = "see milestone rows below"
    evidence["schedule_variance_days"] = ev
    sources["schedule_variance_days"] = "MD-07 Sprint Master slip_days (cumulative vs baseline); PRJ-08 milestones"
    if ms is not None:
        evidence["schedule_variance_days_milestones"] = ms

    cost = g("PRJ-11")
    if cost is not None:
        cost = cost.copy()
        cost["cum_planned"] = cost.planned_cost_usd.cumsum()
        cost["cum_var_pct"] = (cost.cumulative_actual_usd - cost.cum_planned) / cost.cum_planned * 100
        cost["month"] = cost["month"].astype(str)
        mon = S["end"].dt.strftime("%Y-%m")
        # use the latest month on or before the sprint end that has data
        vals = []
        for m in mon:
            ok = cost[cost["month"] <= m]
            vals.append(ok["cum_var_pct"].iloc[-1] if len(ok) else np.nan)
        S["budget_variance_pct"] = vals
        evidence["budget_variance_pct"] = cost
        sources["budget_variance_pct"] = "PRJ-11 Monthly Cost Actuals (cumulative actual vs cumulative planned), mapped to the sprint end month"

    # ---- DEVELOPMENT
    alloc = g("MD-06")
    commits = g("DEV-01")
    if commits is not None:
        commits = commits.copy()
        commits["sprint_id"] = to_sprint(commits, "commit_ts")
        n = commits.groupby("sprint_id").size().reindex(S.index).fillna(0)
        heads = alloc.groupby("sprint_id").resource_id.nunique().reindex(S.index) if alloc is not None else pd.Series(1, index=S.index)
        S["commit_activity_pct"] = run_rate_ratio(n / heads.replace(0, np.nan)).values
        evidence["commit_activity_pct"] = commits
        sources["commit_activity_pct"] = "DEV-01 Commit Log: commits per allocated engineer vs previous-3-sprint run-rate"
    pr = g("DEV-02")
    if pr is not None:
        pr = pr.copy()
        for c_ in ("created_ts", "merged_ts", "first_review_ts"):
            pr[c_] = pd.to_datetime(pr[c_])
        pr["hrs_to_merge"] = (pr.merged_ts - pr.created_ts).dt.total_seconds() / 3600
        pr["hrs_to_first_review"] = (pr.first_review_ts - pr.created_ts).dt.total_seconds() / 3600
        pr["sprint_id"] = assign_sprint(pr["merged_ts"].fillna(pr["created_ts"]), starts, sid)
        S["pr_cycle_time_hrs"] = pr.groupby("sprint_id").hrs_to_merge.median().reindex(S.index)
        evidence["pr_cycle_time_hrs"] = pr
        sources["pr_cycle_time_hrs"] = "DEV-02 Pull Request Log: median hours from PR creation to merge"
    sca = g("DEV-06")
    if sca is not None:
        sca = sca.copy()
        sca["issues_per_kloc"] = (sca.bugs + sca.vulnerabilities + sca.code_smells) / sca["loc"] * 1000
        sca["sprint_id"] = assign_sprint(pd.to_datetime(sca.scan_ts), pd.Series(starts), sid)
        # scans are stamped at the sprint end; assign to the sprint whose window contains them
        ends = S["end"]
        sca["sprint_id"] = [next((i for i, e in ends.items() if d <= e + pd.Timedelta(days=1)), S.index[-1]) for d in pd.to_datetime(sca.scan_ts)]
        S["code_issue_density"] = sca.groupby("sprint_id").issues_per_kloc.mean().reindex(S.index)
        evidence["code_issue_density"] = sca
        sources["code_issue_density"] = "DEV-06 Static Code Analysis: (bugs + vulnerabilities + smells) / KLOC, mean over components"
    td = g("DEV-07")
    ts = g("RES-01")
    if td is not None and ts is not None:
        td = td.copy()
        td["raised"] = pd.to_datetime(td.raised_date)
        td["resolved"] = pd.to_datetime(td.resolved_date)
        ts = ts.copy(); ts["d"] = pd.to_datetime(ts.work_date)
        vals = []
        for sp, e in S["end"].items():
            open_h = td[(td.raised <= e) & (td.resolved.isna() | (td.resolved > e))].est_remediation_hrs.sum()
            eff = ts[ts.d <= e].hours.sum()
            vals.append(open_h / eff * 100 if eff else np.nan)
        S["tech_debt_ratio_pct"] = vals
        evidence["tech_debt_ratio_pct"] = td
        sources["tech_debt_ratio_pct"] = "DEV-07 Technical Debt Register (open remediation hours at sprint end) / RES-01 cumulative logged hours"

    # ---- QUALITY
    dr = g("QLT-01")
    if dr is not None:
        dr = dr.copy()
        dr["sprint_id"] = dr["sprint_detected"]
        dr["late"] = dr.detected_in_phase.astype(str).str.upper().isin(["UAT", "PROD", "PRODUCTION"])
        cnt = dr.groupby("sprint_id").size().reindex(S.index).fillna(0)
        comp = cl.set_index("sprint_id").completed_points.reindex(S.index) if cl is not None else None
        if comp is not None:
            S["defect_density_per_100sp"] = cnt / comp * 100
        cum_all = cnt.cumsum()
        cum_late = dr[dr.late].groupby("sprint_id").size().reindex(S.index).fillna(0).cumsum()
        S["defect_leakage_pct"] = np.where(cum_all >= 5, cum_late / cum_all.replace(0, np.nan) * 100, np.nan)
        evidence["defect_density_per_100sp"] = dr
        evidence["defect_leakage_pct"] = dr
        sources["defect_density_per_100sp"] = "QLT-01 Defect Register: defects detected in the sprint per 100 completed story points (PRJ-04)"
        sources["defect_leakage_pct"] = "QLT-01 Defect Register: cumulative UAT+Production defects / all defects (needs >=5 defects to date)"
    cov = g("QLT-08")
    if cov is not None:
        cov = cov.copy()
        ends = S["end"]
        cov["sprint_id"] = [next((i for i, e in ends.items() if d <= e + pd.Timedelta(days=1)), S.index[-1]) for d in pd.to_datetime(cov.scan_ts)]
        col = "new_code_cov_pct" if "new_code_cov_pct" in cov else "line_cov_pct"
        S["test_coverage_pct"] = cov.groupby("sprint_id")[col].mean().reindex(S.index)
        evidence["test_coverage_pct"] = cov
        sources["test_coverage_pct"] = f"QLT-08 Code Coverage Report ({col}, mean across components)"
    au = g("QLT-11")
    if au is not None:
        a = au.groupby("sprint_id")[["total_cases", "automated_cases", "regression_cases", "regression_automated"]].sum()
        reg = a.regression_automated / a.regression_cases.replace(0, np.nan) * 100
        allc = a.automated_cases / a.total_cases.replace(0, np.nan) * 100
        S["automation_coverage_pct"] = reg.fillna(allc).reindex(S.index)
        evidence["automation_coverage_pct"] = au
        sources["automation_coverage_pct"] = "QLT-11 Automation Coverage Tracker: regression automated / regression cases"

    # ---- RESOURCE
    ut = g("RES-04")
    if ut is not None:
        u = ut.groupby("period")[["logged_hrs", "available_hrs", "overtime_hrs"]].sum()
        S["team_utilization_pct"] = (u.logged_hrs / u.available_hrs * 100).reindex(S.index)
        evidence["team_utilization_pct"] = ut
        sources["team_utilization_pct"] = "RES-04 Utilization Report: logged / available hours"
    rm = g("MD-04")
    at = g("RES-09")
    if rm is not None:
        rm = rm.copy()
        rm["joined"] = pd.to_datetime(rm.join_date)
        ex = at.copy() if at is not None else pd.DataFrame(columns=["resignation_date", "last_working_day"])
        ex["res"] = pd.to_datetime(ex.get("resignation_date"))
        t0 = pd.to_datetime(mrow.get("start_date", S["start"].min()))
        vals = []
        for sp, e in S["end"].items():
            exits = int((ex.res <= e).sum())
            # active headcount at sprint end (joined, not yet left)
            lwd = pd.to_datetime(rm.exit_date)
            act = int(((rm.joined <= e) & (lwd.isna() | (lwd > e))).sum()) or 1
            avg_hc = max(act, 1)
            years = max((e - t0).days, 14) / 365
            vals.append(exits / avg_hc / years * 100)
        S["attrition_rate_pct"] = vals
        evidence["attrition_rate_pct"] = ex
        sources["attrition_rate_pct"] = "RES-09 Attrition Log: resignations to date / active headcount, annualised over elapsed project time"
    sg = g("RES-08")
    if sg is not None:
        sg = sg.copy()
        sg["assessed"] = pd.to_datetime(sg.assessment_date)
        def closed_sprint(st):
            m = re.search(r"SPR-(\d+)", str(st)); return int(m.group(1)) if m else None
        sg["closed_no"] = sg.status.map(closed_sprint)
        w = {"Critical": 1.0, "High": 0.75, "Medium": 0.5, "Low": 0.25}
        vals = []
        for i, (sp, e) in enumerate(S["end"].items(), start=1):
            act = sg[(sg.assessed <= e) & (sg.closed_no.isna() | (sg.closed_no > i))]
            vals.append(float((act.gap * act.criticality.map(w).fillna(0.5)).sum() / max(len(act), 1) * 1.0) if len(act) else 0.0)
        S["skill_gap_index"] = vals
        evidence["skill_gap_index"] = sg
        sources["skill_gap_index"] = "RES-08 Skill Gap Assessment: criticality-weighted mean gap of gaps still open at sprint end"
    cap = g("RES-03")
    if cap is not None:
        a = cap.groupby("sprint_id").agg(wd=("working_days", "sum"), lv=("leave_days", "sum"), hd=("holiday_days", "sum"), heads=("resource_id", "nunique"))
        a = a.reindex(S.index)
        peak = a.heads.cummax()
        S["resource_availability_pct"] = ((a.wd - a.lv) / a.wd * 100) * (a.heads / peak)
        evidence["resource_availability_pct"] = cap
        sources["resource_availability_pct"] = "RES-03 Sprint Capacity Plan: (working - leave days)/working days x active headcount / peak headcount"

    # ---- COMMUNICATION
    esc = g("COM-01")
    if esc is not None:
        esc = esc.copy()
        esc["sprint_id"] = to_sprint(esc, "raised_date")
        esc["w"] = esc.escalation_level.map({"L1": 1, "L2": 2, "L3": 3}).fillna(1)
        S["escalation_score"] = esc.groupby("sprint_id").w.sum().reindex(S.index).fillna(0)
        evidence["escalation_score"] = esc
        sources["escalation_score"] = "COM-01 Escalation Register: L1=1, L2=2, L3=3 per sprint"
    cmp_ = g("COM-02")
    sat = g("COM-03")
    if cmp_ is not None:
        cmp_ = cmp_.copy()
        cmp_["sprint_id"] = to_sprint(cmp_, "received_date")
        cmp_["w"] = cmp_.severity.map(sev_weight)
        v = cmp_.groupby("sprint_id").w.sum().reindex(S.index).fillna(0)
        ev = cmp_
        if sat is not None:
            sat = sat.copy()
            sat["sprint_id"] = to_sprint(sat, "survey_date")
            sat["w"] = np.where(sat.csat_score < 3.0, 2, np.where(sat.csat_score < 3.5, 1, 0))
            v = v.add(sat.groupby("sprint_id").w.sum().reindex(S.index).fillna(0), fill_value=0)
            evidence["complaint_score_csat"] = sat
        S["complaint_score"] = v
        evidence["complaint_score"] = ev
        sources["complaint_score"] = "COM-02 Complaints (severity-weighted) + COM-03 low CSAT (<3.5 = 1, <3.0 = 2)"
    mt = g("COM-04")
    chat = g("COM-06")
    if mt is not None and chat is not None:
        mt = mt.copy(); mt["sprint_id"] = to_sprint(mt, "meeting_date")
        live = mt[~mt.cancelled_flag.astype(str).str.lower().isin(["true", "1"])]
        att = (live.attended_count.groupby(live.sprint_id).sum() / live.invited_count.groupby(live.sprint_id).sum() * 100).reindex(S.index)
        canc = mt.groupby("sprint_id").cancelled_flag.apply(lambda s: s.astype(str).str.lower().isin(["true", "1"]).mean() * 100).reindex(S.index)
        chat = chat.copy(); chat["sprint_id"] = to_sprint(chat, "activity_date")
        resp = chat.groupby("sprint_id").avg_response_min.mean().reindex(S.index)
        aft = chat.groupby("sprint_id").after_hours_msg_pct.mean().reindex(S.index)
        resp_s = (100 - (resp - 20).clip(lower=0) * 1.5).clip(0, 100)
        aft_s = (100 - (aft - 5).clip(lower=0) * 4).clip(0, 100)
        S["collaboration_index"] = 0.5 * att.fillna(att.mean()) * (1 - canc.fillna(0) / 200) + 0.3 * resp_s + 0.2 * aft_s
        tmp = pd.DataFrame({"meeting_attendance_pct": att, "meetings_cancelled_pct": canc, "chat_response_min": resp, "after_hours_msg_pct": aft}).reset_index()
        evidence["collaboration_index"] = tmp
        evidence["collaboration_index_meetings"] = mt
        evidence["collaboration_index_chat"] = chat
        sources["collaboration_index"] = "COM-04 meeting attendance (50%), COM-06 chat response time (30%) and after-hours share (20%)"

    # ---- narrative documents for the RAG layer
    def add(src, text, sprint=None, title=""):
        if isinstance(text, str) and len(text.strip()) > 15:
            docs.append(dict(project_id=project_id, source=src, sprint_id=sprint, title=title or src, text=text.strip()))
    wk = g("PRJ-16")
    if wk is not None:
        wk = wk.copy(); wk["sprint_id"] = to_sprint(wk, "week_start")
        for _, r in wk.iterrows():
            add("PRJ-16 Weekly Status Report", f"Week of {r.week_start}: overall {r.overall_rag} (scope {r.scope_rag}, schedule {r.schedule_rag}, budget {r.budget_rag}, quality {r.quality_rag}, resource {r.resource_rag}, customer {r.customer_rag}). {r.commentary} Key risks: {r.key_risks}. Asks: {r.asks}", r.sprint_id)
        evidence["status_reports"] = wk
    if h is not None:
        for _, r in h.iterrows():
            add("PRJ-17 Project Health Assessment", f"{r.period_id}: assessed {r.assessed_health}. Drivers: {r.primary_driver}. {r.rationale}", r.period_id)
    for aid, cols in (("PRJ-12", ["description", "mitigation", "category"]), ("PRJ-13", ["description", "issue_type", "severity"]),
                      ("PRJ-15", ["description", "impact"]), ("PRJ-07", ["description", "cr_type"]), ("PRJ-08", ["slip_reason"]),
                      ("PRJ-14", ["description", "status"]), ("COM-01", ["category", "description"]), ("COM-02", ["category", "description"]),
                      ("COM-03", ["comments"]), ("COM-12", ["themes", "sentiment"]), ("COM-13", ["decisions", "escalations_discussed"]),
                      ("RES-09", ["exit_reason"]), ("RES-14", ["top_concerns"]), ("RES-08", ["mitigation"]), ("QLT-05", ["root_cause_category", "corrective_action"])):
        t = g(aid)
        if t is None:
            continue
        datecol = next((c for c in ("raised_date", "received_date", "survey_date", "meeting_date", "resignation_date", "retro_date", "assessment_date", "closure_date") if c in t.columns), None)
        for _, r in t.iterrows():
            sp = None
            if datecol and pd.notna(r[datecol]):
                sp = assign_sprint(pd.Series([r[datecol]]), starts, sid).iloc[0]
            add(f"{aid}", " ".join(f"{c.replace('_',' ')}: {r[c]}." for c in cols if c in t.columns and pd.notna(r[c])), sp)

    # ---- master record
    master = dict(project_id=project_id, code=code, name=name, project_name=mrow.get("project_name", name),
                  client=(g("MD-02").iloc[0].get("client_name") if g("MD-02") is not None else ""),
                  methodology=mrow.get("delivery_methodology", "Scrum"), product=mrow.get("product_type", ""),
                  start=str(mrow.get("start_date", S["start"].min().date())), planned_end=str(mrow.get("planned_end_date", "")),
                  actual_end=str(mrow.get("actual_end_date", "")), planned_sprints=int(num(mrow.get("planned_sprint_count", len(S)), len(S))),
                  status=str(mrow.get("status", mrow.get("current_phase", ""))),
                  thresholds=_thresholds(g("MD-17")), layout="RISE blueprint (MD/PRJ/DEV/QLT/RES/COM artifacts)")
    b = Bundle(project_id=project_id, master=master, sprints=S.reset_index().rename(columns={"sprint_id": "sprint_id"}),
               evidence=evidence, sources=sources, docs=docs, notes=notes)
    # raw tables for the internal store
    for p in L.folder.rglob("*.csv"):
        b.raw_tables[p.stem] = L.table(str(p.relative_to(L.folder)))
    return b.finalize()
