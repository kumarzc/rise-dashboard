"""PharmaSignal synthetic project data - writes all artifacts. Run: python3 ps_write.py <out_dir>"""
import sys, os, shutil
from datetime import date, timedelta
import pandas as pd
from docx import Document
from docx.shared import Pt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
import ps_core as c

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
P = lambda n: os.path.join(OUT, f"{c.PROJECT}_{n}")
D = c.build_all()
ts, st, bugs, sm, rev, bud, mon = D["ts"], D["stories"], D["bugs"], D["sm"], D["rev"], D["bud"], D["mon"]
fmt = lambda d: d.strftime("%d %b %Y")
eur = lambda x: f"EUR {x:,.0f}"

PLAN_TOT, ACT_TOT = bud.Planned_Cost_EUR.sum(), bud.Actual_Cost_EUR.sum()
OVER_PCT = round(100 * (ACT_TOT - PLAN_TOT) / PLAN_TOT, 1)
SLIP_WEEKS = (c.ACT_END - c.PLAN_END).days // 7
PEAK = int(sm.Team_Headcount.max())
TECH = "Python 3.11, FastAPI, PostgreSQL, Apache Airflow, dbt, Azure Data Lake, scikit-learn, XGBoost, MLflow, hosted LLM API with retrieval (pgvector), React, Docker, Kubernetes (AKS), GitHub Actions"

# ---------------- narrative per sprint: (achievements, blockers, next)
SN = {
1: (["Kick-off held with sponsor and CI leadership", "Workflow interviews completed with 7 of 12 analysts", "Draft source inventory started"], [], "Finish interviews, confirm source list, draft KPIs"),
2: (["Success KPIs agreed: cycle time target 72 hours, weekly review coverage target 70%", "Target architecture drafted", "Signal taxonomy v1 circulated"], ["Source inventory is larger than assumed: 53 sources against 40 in the proposal"], "Discovery sign-off"),
3: (["Discovery extended by one sprint to cover the 13 extra sources", "Discovery signed off by Dr. Voss on 14 Feb", "Environments provisioned, CI pipeline skeleton in place"], ["One sprint lost against baseline before build started"], "Start ClinicalTrials.gov and CTIS connectors"),
4: (["ClinicalTrials.gov connector in test", "Landing zone and bronze layer deployed", "Data engineers and backend developer onboarded"], ["MedLexa licence still with client procurement"], "CTIS connector, data model"),
5: (["CTIS connector and bronze/silver/gold model delivered", "Nightly scheduler running in dev"], ["MedLexa contract not signed, connector work cannot start", "CTIS export format differs from documentation"], "EMA and PubMed connectors"),
6: (["EMA submissions connector delivered", "Lukas Brandt joined as extra data engineer to recover ingestion schedule"], ["Congress abstract PDFs have no stable structure, extraction quality is poor", "Nightly pipeline success below 85%"], "Congress abstracts, PubMed"),
7: (["PubMed connector delivered", "First five priority connectors live in test (milestone M2, 4 weeks late)"], ["Same drug appears under code name, INN and brand across sources; duplicates inflate signal counts by roughly 30%", "Schema change at one registry broke the silver load twice"], "Raise change request for entity resolution"),
8: (["CR-01 (entity resolution service) approved on 24 Apr", "MedLexa contract signed, five weeks late", "Congress abstract extraction reworked with layout model"], ["Easter holidays reduced capacity", "Ingestion now about 5 weeks behind baseline"], "MedLexa connector, entity resolution build"),
9: (["MedLexa connector and financial disclosures connector delivered", "Schema drift detection live"], ["Classification phase should have started in sprint 7 but has no clean data to train on"], "Entity resolution, deduplication"),
10: (["Entity resolution service delivered, duplicate rate down from about 30% to 6%", "Labelling tool released to analysts", "Classification phase started, 3 sprints late"], ["Only 300 signals labelled; analysts attended 2 of 5 planned labelling sessions"], "Labelling drive, baseline classifier"),
11: (["Deduplication and HTA body connector delivered", "Baseline classifier trained, macro F1 0.58", "Sofia Castellano joined for NLP work"], ["Labelling far behind: 650 of 4,000 target", "Analysts raised concerns that the tool will replace their role"], "Escalate labelling to CI manager"),
12: (["Historical backfill of 36 months complete", "Data quality dashboard live", "Frontend developer onboarded early to prototype inbox"], ["Labelled set at 1,100, classifier F1 stuck at 0.63", "Team overtime rising, code review turnaround slowing"], "Steering committee re-plan"),
13: (["Steering committee on 3 Jul re-baselined go-live from 2 Dec 2025 to 27 Jan 2026", "Dr. Voss committed 4 hours per analyst per week to labelling", "Lineage capture delivered"], ["Contingency budget almost fully drawn", "Long-tail connectors (14 low-volume sources) deferred to Phase 2"], "Close ingestion phase"),
14: (["Ingestion phase closed (milestone M3, 10 weeks late)", "Named entity extraction in test"], ["Ines Moreau (Lead ML Engineer) resigned, last day end of sprint 15", "Low story throughput this sprint due to stabilisation and handover"], "Knowledge transfer, launch dataset curation"),
15: (["Launch probability phase started", "Classifier F1 0.71 with 2,400 labelled signals", "ML handover documents completed"], ["Only 38 historical EMEA launch events with complete milestone data", "Lead ML role vacant from next sprint"], "Feature engineering, recruit replacement"),
16: (["Launch event dataset delivered", "First launch model AUC 0.61", "Lukas Brandt rolled off; Emil Novak joined QA"], ["No lead ML engineer this sprint, Deepak Nair covering", "AUC well below 0.75 acceptance threshold"], "Onboard new lead ML engineer"),
17: (["Karthik Subramanian joined as Lead ML Engineer", "Gradient boosting model v1 delivered, AUC 0.64", "Classifier F1 0.79"], ["Model overfits on 38 events; backtest variance is high"], "Review modelling approach"),
18: (["Classifier accepted at macro F1 0.82 (milestone M4, 12 weeks late)", "Labelling target reached: 4,050 signals", "Decision to move to hybrid rules plus ML scoring with analyst priors"], ["Launch model AUC dropped to 0.63 after leakage fix in backtest", "Launch scoring now the critical path"], "Hybrid scoring, start GenAI briefing work"),
19: (["Hybrid rules plus ML scoring delivered, AUC 0.66", "Briefing template agreed with CI leadership"], ["GenAI phase starting 10 weeks late", "LLM API spend already at 60% of annual budget"], "Retrieval layer, first briefing drafts"),
20: (["First generated briefings reviewed with client, factual accuracy 81%", "CR-02 (citation tracing and human approval) approved on 9 Oct", "AUC 0.70 after adding analyst priors"], ["Client review on 1 Oct found two briefings with incorrect CHMP opinion dates not present in any source", "Governance lead blocked release of any unreviewed AI briefing"], "Guardrails, citation tracing"),
21: (["Steering committee on 23 Oct moved go-live to 24 Feb 2026 and approved CR-03", "Scope reduced: MS Teams alerts, Italy and UK models, mobile layout moved out", "Rules engine for alerts delivered"], ["Second re-baseline; sponsor confidence low", "Team working sustained overtime"], "Citation tracing, UI build"),
22: (["Several carried-over stories closed together: guardrails, citation tracing, country sequencing, inbox screen", "AUC 0.76, briefing factual accuracy 88%"], ["Farah Siddiqui rolled off at end of sprint 21", "Defect backlog remains high", "LLM cost per briefing doubled with verification passes"], "Human approval flow, model validation pack"),
23: (["Launch model accepted at AUC 0.78 with validation pack (milestone M5)", "Human-in-the-loop approval delivered", "Approval routing workflow in test"], ["Token budget controls needed before UAT"], "Briefing export, timeline view"),
24: (["Briefing factual accuracy 94%", "Asset launch timeline view and audit trail delivered", "Original baseline end date (5 Dec) passed with about 82% of scope complete"], ["Ingestion support is part-time only since sprint 22, slower turnaround on data defects"], "Briefing acceptance, KPI dashboard"),
25: (["Briefing factual accuracy 95%", "KPI dashboard and export to PDF and PowerPoint delivered", "UAT scripts drafted with Oksana Petrenko"], ["Year-end leave reduces capacity for two weeks"], "Close GenAI phase"),
26: (["Briefing generator accepted at 96% factual accuracy (milestone M6)", "Query assistant delivered"], ["Holiday period, minimal throughput"], "UAT start on 5 Jan"),
27: (["UAT started on 5 Jan with 12 analysts", "UI and alerting feature complete (milestone M7)", "Data protection impact assessment signed"], ["22 defects raised in first UAT sprint", "Nightly ingestion takes about 7 hours, breaches the 3 hour window"], "Performance tuning, UAT cycle 1 fixes"),
28: (["Nightly ingestion tuned from about 7 hours to 2.5 hours", "Pen test completed, validation documentation delivered", "UAT cycle 1 fixes released"], ["Pen test raised 2 high findings (SSO token refresh, client-side role check)", "Open defect count at its highest of the project"], "Pen test re-test, UAT cycle 2"),
29: (["UAT signed off on 13 Feb by Marcus Thielen", "Both high pen test findings closed and re-tested", "Analyst training completed for all 12 analysts"], ["Remaining low and medium defects accepted for hypercare or Phase 2"], "Production cutover"),
30: (["Go-live on 24 Feb 2026", "Hypercare and handover to client IT completed", "Project closed on 27 Feb 2026, lessons learned workshop held"], ["Small number of low and medium defects remain open at closure"], "Phase 2 planning"),
}

RISKS = [  # id, raised sprint, category, description, L, I, owner, mitigation, status, materialised
 ("R-01",1,"Data","Data fragmentation: number of source systems higher than the 40 assumed in the proposal",4,4,"Rohit Bansal","Full source inventory in discovery; prioritise sources by signal value; defer long tail","Closed","Yes - 53 sources found, discovery extended one sprint, 14 sources deferred"),
 ("R-02",1,"Data","Lack of labelled training data for classifier and launch prediction",4,5,"Ines Moreau","Labelling tool and guideline; analyst labelling sessions; active learning","Closed","Yes - target of 4,000 labels reached in sprint 18 instead of sprint 12"),
 ("R-03",1,"People","Analyst resistance and role uncertainty reduce participation",3,4,"Marcus Thielen","Sponsor communication; position tool as analyst support; training plan","Closed","Yes - low attendance at labelling sessions until sponsor intervention in July 2025"),
 ("R-04",1,"Governance","Governance and accountability concerns about AI generated briefings",3,5,"Stefan Krueger","Early governance review; human approval step; audit trail","Closed","Yes - release blocked in sprint 20, CR-02 raised"),
 ("R-05",2,"Commercial","Licensed data contract (MedLexa) delayed in client procurement",3,3,"Meera Kulkarni","Escalate to sponsor; sequence other connectors first","Closed","Yes - signed 5 weeks late"),
 ("R-06",2,"Technical","Unstructured congress abstracts cannot be parsed reliably",3,3,"Farah Siddiqui","Layout-aware extraction; manual fallback for top congresses","Closed","Partly - rework in sprints 6 to 8"),
 ("R-07",3,"Schedule","Late start of build after extended discovery compresses later phases",3,3,"Meera Kulkarni","Add data engineer; parallelise connector work","Closed","Yes"),
 ("R-08",5,"Technical","Source schema changes break ingestion without warning",4,3,"Rohit Bansal","Schema drift detection and alerting; contract tests","Closed","Yes - repeated silver layer failures in sprints 6 to 9"),
 ("R-09",7,"Data","Entity ambiguity (drug aliases, sponsor names) creates duplicate signals",4,4,"Tobias Lindqvist","Entity resolution service via CR-01","Closed","Yes - about 30% duplicates before fix"),
 ("R-10",8,"Budget","Contingency consumed early by integration overrun",4,4,"Meera Kulkarni","Monthly budget review; change control; scope trade-offs","Closed","Yes - contingency drawn by September 2025"),
 ("R-11",10,"People","Key person dependency on Lead ML Engineer",2,5,"Meera Kulkarni","Pair working with ML engineer; documentation of experiments","Closed","Yes - resignation in sprint 14, role vacant for one sprint before replacement"),
 ("R-12",11,"People","Sustained overtime leads to burnout and quality drop",3,3,"Meera Kulkarni","Cap overtime; re-plan scope; add QA capacity","Closed","Partly - test coverage and build stability dipped in sprints 11 to 13"),
 ("R-13",15,"Model","Too few historical launch events for a reliable ML launch model",4,5,"Deepak Nair","Hybrid rules plus ML; analyst priors; repeated cross validation","Closed","Yes - 38 events, AUC below threshold until sprint 22"),
 ("R-14",17,"Model","Data leakage in backtest inflates model performance",3,4,"Karthik Subramanian","Time-based splits; feature audit; independent review","Closed","Yes - found and fixed in sprint 18"),
 ("R-15",19,"Model","LLM generates facts or dates not present in sources",4,5,"Sofia Castellano","Fact verification against sources; citation tracing; human approval","Closed","Yes - incorrect CHMP dates found in client review on 1 Oct 2025"),
 ("R-16",19,"Budget","LLM API cost exceeds budget",4,3,"Jonas Weber","Token budgets; caching; smaller model for verification pass","Closed","Yes - actual spend more than double plan"),
 ("R-17",21,"Schedule","Second re-baseline damages sponsor confidence and funding",3,4,"Meera Kulkarni","Weekly sponsor call; scope reduction; milestone-based plan","Closed","Partly - CR-03 only partly funded"),
 ("R-18",22,"Quality","Defect backlog too high to enter UAT",3,4,"Neha Joshi","Bug bash; entry criteria; second QA engineer","Closed","Partly"),
 ("R-19",25,"Performance","Nightly ingestion does not finish inside batch window at production volume",3,4,"Rohit Bansal","Performance test before UAT; partitioning and parallel loads","Closed","Yes - about 7 hours in UAT, tuned to 2.5 hours"),
 ("R-20",26,"Security","Penetration test findings delay go-live",2,4,"Jonas Weber","Early scan; reserve remediation time","Closed","Yes - 2 high findings fixed and re-tested"),
 ("R-21",27,"Adoption","Analysts do not adopt the new workflow after go-live",3,4,"Marcus Thielen","Training; champions per therapeutic area; KPI tracking","Open","Monitored in Phase 2"),
 ("R-22",29,"Operations","Client IT lacks MLOps skills to run models after handover",3,3,"Stefan Krueger","Runbooks; 3 month support retainer","Open","Monitored in Phase 2"),
]

MEETINGS = [
 (date(2025,1,8), "Client kick-off", "Dr. Voss, M. Thielen, C. Dubois, M. Kulkarni, T. Lindqvist, A. Rao",
  "Dr. Voss repeated the lesson from the 2024 dashboard: this time KPIs first. Agreed question to answer: when will competitor X launch drug Y in Germany, France, Spain. Thielen flagged that analysts are nervous, wants messaging from Voss. Action: Ananya to schedule 12 analyst interviews."),
 (date(2025,1,29), "Client call - discovery readout", "M. Thielen, S. Krueger, A. Rao, R. Bansal",
  "Source count is 53 not 40. Krueger: some sources sit with country teams, access will take time. Rohit asked for one more sprint of discovery. Thielen ok but said Voss will not like early slip. KPIs: cycle time 7 weeks today, target 72h. Review coverage 15% today, target 70%."),
 (date(2025,3,12), "Client call - MedLexa licence", "M. Thielen, procurement rep, M. Kulkarni",
  "Contract still in legal review at Jorvik. No date. Meera noted connector is on critical path. Thielen to escalate. No action from procurement confirmed. (follow up needed)"),
 (date(2025,4,10), "Design review - entity resolution", "T. Lindqvist, R. Bansal, I. Moreau, M. Thielen",
  "Demoed duplicate problem: one oncology asset showed as 4 separate assets. Options: rules only (cheap, 70% fix) vs resolution service (CR). Tobias recommends service. Thielen agrees, needs CR paper for Voss by next week."),
 (date(2025,5,22), "Labelling workshop 2", "9 analysts invited, 3 attended, I. Moreau, A. Rao",
  "Low attendance again. Analysts in room were helpful but said congress season workload makes this impossible. One comment: 'why would I train the thing that replaces me'. Ananya to raise with Thielen. 300 labels so far."),
 (date(2025,7,3), "Steering committee 1", "Dr. Voss, C. Dubois, M. Thielen, S. Krueger, M. Kulkarni, T. Lindqvist",
  "Status red. Ingestion 10 weeks late, labelling at 1,500 of 4,000. Decision: go-live moves from 2 Dec 2025 to 27 Jan 2026, closure 30 Jan. Long-tail sources deferred. Voss commits 4 hours per analyst per week for labelling and will message the team herself. Contingency nearly gone, no new money approved today."),
 (date(2025,7,10), "Internal - resignation", "M. Kulkarni, T. Lindqvist, I. Moreau",
  "Ines leaving, last day 1 Aug. Handover plan: experiment log, feature notes, pairing with Deepak. Recruiter briefed. Risk R-11 materialised."),
 (date(2025,9,4), "Model review - launch probability", "K. Subramanian, D. Nair, T. Lindqvist, O. Petrenko",
  "Karthik found backtest leakage (approval date feature). After fix AUC 0.63. 38 events is too few for pure ML. Proposal: hybrid, rules from analysts for pathway and designation effects plus model on residual. Oksana happy to give priors, says this is closer to how analysts think anyway."),
 (date(2025,10,1), "Client review - first briefings", "C. Dubois, M. Thielen, S. Krueger, S. Castellano, A. Rao",
  "10 briefings reviewed. Format liked. Dubois found 2 with wrong CHMP opinion dates, not in any source. Krueger: nothing goes to leadership without named human approval and source citations. Hard stop. Sofia to scope citation tracing and verification. CR-02 to follow."),
 (date(2025,10,23), "Steering committee 2", "Dr. Voss, C. Dubois, M. Thielen, S. Krueger, M. Kulkarni, K. Subramanian",
  "Second re-baseline. Go-live 24 Feb 2026, closure 27 Feb. Scope out: MS Teams alerts, Italy and UK models, mobile layout, tone configuration. CR-03 approved for EUR 150k, vendor absorbs the rest. Voss clear this is the last date change. Weekly sponsor call from now."),
 (date(2025,12,11), "Client call - UAT readiness", "M. Thielen, O. Petrenko, N. Joshi, M. Kulkarni",
  "Entry criteria: no open critical, fewer than 5 open high. UAT 5 Jan to 13 Feb, 12 analysts, 3 cycles planned but only 2 fit. Oksana to lead. Training dates set for February."),
 (date(2026,1,21), "UAT checkpoint", "O. Petrenko, D. Ferreira, N. Joshi, P. Venkataraman, R. Bansal",
  "46 defects so far across two sprints. Main themes: inbox filters, date formats in German locale, nightly load too slow so morning data is stale. Analysts positive on briefing quality. Rohit has partitioning fix, expects under 3 hours."),
 (date(2026,2,13), "UAT sign-off", "M. Thielen, O. Petrenko, S. Krueger, M. Kulkarni, N. Joshi",
  "Signed off with conditions: remaining low and medium defects tracked in hypercare, pen test highs closed (confirmed). Krueger wants runbook and MLOps support retainer for 3 months."),
 (date(2026,2,26), "Lessons learned workshop", "Full project team, M. Thielen, O. Petrenko",
  "What worked: KPIs up front, hybrid model, human approval. What did not: source count assumption, labelling plan with no analyst time ring-fenced, single lead ML, governance involved too late. See final outcome summary."),
]

# ================= 1. overview (docx)
doc = Document(); doc.styles["Normal"].font.size = Pt(10.5)
doc.add_heading(f"{c.PROJECT} - Project Overview", 0)
doc.add_paragraph("FICTIONAL PROJECT. Synthetic data created for an academic course project. All company and person names are invented.")
tb = doc.add_table(rows=0, cols=2); tb.style = "Light Grid Accent 1"
for k, v in [("Project name", c.PROJECT + " - Competitor Launch Window Intelligence Workflow"),
    ("Project type", "Custom software development: AI/ML data platform with web application"),
    ("Domain", "Pharmaceutical competitive intelligence (EMEA)"),
    ("Client", f"{c.CLIENT} (fictional mid-size pharma company, central CI function of 12 analysts)"), ("Client type", "Large enterprise, regulated industry, external client"),
    ("Delivery vendor", f"{c.VENDOR} (fictional)"), ("Contract type", "Time and materials with capped budget and change control"),
    ("Methodology", "Scrum, 2 week sprints, hybrid with stage-gate steering committee"),
    ("Team size", f"{PEAK} at peak on vendor side ({len(c.TEAM)} people over the project life), plus 6 named client stakeholders"),
    ("Planned start / end", f"{fmt(c.START)} / {fmt(c.PLAN_END)} ({c.N_PLAN} sprints, go-live {fmt(c.GO_LIVE_PLAN)})"),
    ("Actual start / end", f"{fmt(c.START)} / {fmt(c.ACT_END)} ({c.N_ACT} sprints, go-live {fmt(c.GO_LIVE_ACT)})"),
    ("Planned budget", eur(PLAN_TOT) + " including 8% contingency"), ("Actual cost", f"{eur(ACT_TOT)} ({OVER_PCT}% over baseline)"),
    ("Tech stack", TECH), ("Outcome", f"Delivered {SLIP_WEEKS} weeks late and {OVER_PCT}% over budget with reduced scope")]:
    r = tb.add_row().cells; r[0].text = k; r[1].text = v
doc.add_heading("Background", 1)
doc.add_paragraph(f"{c.CLIENT} runs a central competitive intelligence team of 12 analysts, a CI manager and a director of strategic intelligence. The team sees 200 to 300 competitive signals a month from clinical registries, regulatory bodies, congresses, publications, patents and financial disclosures. Fewer than 15% are reviewed within a week, and it takes about 7 weeks for a signal to reach commercial leadership as a briefing. A 2024 dashboard project consolidated data but did not change that cycle time.")
doc.add_paragraph(f"{c.PROJECT} was commissioned in late 2024 to attack the one bottleneck that matters most: early warning on when a competitor will launch in Germany, France and Spain. {c.VENDOR} was engaged to build an end to end workflow covering automated signal detection, ML launch probability scoring, GenAI briefing synthesis and exception-based alerting for leadership.")
doc.add_heading("Scope by phase", 1)
for p in c.PHASES:
    n = st[st.Phase_ID == p[0]]
    doc.add_paragraph(f"{p[1]}: {len(n)} requirements, {int(n.Story_Points.sum())} story points. Planned sprints {p[2]} to {p[3]}, actual sprints {p[4]} to {p[5]}.", style="List Bullet")
doc.add_heading("Vendor team", 1)
tb = doc.add_table(rows=1, cols=4); tb.style = "Light Grid Accent 1"
for i, h in enumerate(["ID", "Name", "Role", "On project (sprints)"]): tb.rows[0].cells[i].text = h
for t in c.TEAM:
    r = tb.add_row().cells; r[0].text, r[1].text, r[2].text = t[0], t[1], t[2]; r[3].text = f"{t[5][0][0]} to {t[5][-1][1]}"
doc.add_heading("Client stakeholders", 1)
for n, r in c.CLIENT_TEAM: doc.add_paragraph(f"{n}, {r}", style="List Bullet")
doc.add_heading("Success KPIs agreed in discovery", 1)
for k in ["Signal to briefing cycle time: from about 7 weeks to 72 hours", "Signals reviewed within one week of publication: from under 15% to 70%",
          "Signal classifier macro F1 of at least 0.80", "Launch model AUC of at least 0.75 on backtest", "Briefing factual accuracy of at least 95% against gold-standard set"]:
    doc.add_paragraph(k, style="List Bullet")
doc.save(P("Project_Overview.docx"))

# ================= 2. requirements
with pd.ExcelWriter(P("Requirements_UserStories.xlsx")) as x:
    st.drop(columns="Phase_ID").to_excel(x, sheet_name="User_Stories", index=False)
    st.groupby(["Epic", "Status"], sort=False).agg(Stories=("Req_ID", "count"), Story_Points=("Story_Points", "sum")).reset_index().to_excel(x, sheet_name="Summary_by_Epic", index=False)

# ================= 3. plan / timeline
ph = pd.DataFrame([[p[0], p[1], c.s_start(p[2]), c.s_end(p[3]), c.s_start(p[4]), c.s_end(p[5]),
                    (p[3] - p[2] + 1) * 2, (p[5] - p[4] + 1) * 2, (c.s_end(p[5]) - c.s_end(p[3])).days] for p in c.PHASES],
    columns=["Phase_ID","Phase","Planned_Start","Planned_End","Actual_Start","Actual_End","Planned_Weeks","Actual_Weeks","End_Slip_Days"])
e, b = c.s_end, c.s_start
MS = [("M1","Discovery sign-off",e(2),e(3)),("M2","First five priority connectors live",e(5),e(7)),("M3","All priority sources ingested",e(9),e(14)),
      ("M4","Signal classifier accepted (macro F1 >= 0.80)",e(12),e(18)),("M5","Launch model accepted (AUC >= 0.75)",e(16),e(23)),
      ("M6","Briefing generator accepted (accuracy >= 95%)",e(19),e(26)),("M7","UI and alerting feature complete",e(21),b(27) + timedelta(days=4)),
      ("M8","UAT start",b(21),b(27)),("M9","UAT sign-off",e(23),e(29)),("M10","Go-live",c.GO_LIVE_PLAN,c.GO_LIVE_ACT),("M11","Project closure",c.PLAN_END,c.ACT_END)]
ms = pd.DataFrame(MS, columns=["Milestone_ID","Milestone","Baseline_Date","Actual_Date"]); ms["Slip_Days"] = (ms.Actual_Date - ms.Baseline_Date).apply(lambda d: d.days)
rb = pd.DataFrame([["Baseline", date(2024,12,12), c.GO_LIVE_PLAN, c.PLAN_END, "Approved at contract signature"],
                   ["Re-baseline 1", date(2025,7,3), date(2026,1,27), date(2026,1,30), "Ingestion overrun and labelling shortfall"],
                   ["Re-baseline 2", date(2025,10,23), c.GO_LIVE_ACT, c.ACT_END, "Launch model re-plan and GenAI governance requirements (CR-02, CR-03)"]],
                  columns=["Version","Approved_On","Go_Live_Date","Project_End_Date","Reason"])
with pd.ExcelWriter(P("Project_Plan_Timeline.xlsx")) as x:
    ph.to_excel(x, sheet_name="Phases_Plan_vs_Actual", index=False); ms.to_excel(x, sheet_name="Milestones", index=False); rb.to_excel(x, sheet_name="Baseline_History", index=False)
    sm[["Sprint","Sprint_Start","Sprint_End","Active_Phases","RAG_Status"]].to_excel(x, sheet_name="Sprint_Calendar", index=False)

# ================= 4. timesheet
ts.to_csv(P("Timesheet.csv"), index=False)

# ================= 5. budget
tot = pd.DataFrame([["Total", "", bud.Planned_Hours.replace("", 0).sum(), PLAN_TOT, bud.Actual_Hours.replace("", 0).sum(), ACT_TOT, "", ACT_TOT - PLAN_TOT, OVER_PCT]], columns=bud.columns)
crs = pd.DataFrame(c.CHANGE_REQUESTS, columns=["CR_ID","Approved_On","Description","Approved_Value_EUR","Status","Schedule_Impact"])
crs.loc[2, "Description"] = "Schedule extension to Feb 2026 and retrospective funding of the hybrid launch scoring re-plan"
APPROVED = PLAN_TOT + crs.Approved_Value_EUR.sum()
summ = pd.DataFrame([["Original baseline budget (incl. contingency)", PLAN_TOT], ["Approved change requests (CR-01 to CR-03)", crs.Approved_Value_EUR.sum()],
    ["Approved budget after change control", APPROVED], ["Actual cost at completion", ACT_TOT],
    ["Overrun vs original baseline", ACT_TOT - PLAN_TOT], ["Overrun vs original baseline (%)", OVER_PCT],
    ["Overrun vs approved budget (absorbed by vendor)", ACT_TOT - APPROVED]], columns=["Item", "EUR"])
with pd.ExcelWriter(P("Budget_CostSheet.xlsx")) as x:
    pd.concat([bud, tot]).to_excel(x, sheet_name="Budget_by_Phase", index=False); summ.to_excel(x, sheet_name="Summary", index=False)
    mon.to_excel(x, sheet_name="Monthly_Labour_Burn", index=False); crs.to_excel(x, sheet_name="Change_Requests", index=False)
    pd.DataFrame([[t[0], t[1], t[2], t[3]] for t in c.TEAM], columns=["Employee_ID","Name","Role","Rate_EUR_per_Hour"]).to_excel(x, sheet_name="Rate_Card", index=False)

# ================= 6. status reports
sm.to_csv(P("Sprint_Metrics.csv"), index=False)
doc = Document(); doc.styles["Normal"].font.size = Pt(10)
doc.add_heading(f"{c.PROJECT} - Sprint Status Reports", 0)
doc.add_paragraph(f"Prepared by Meera Kulkarni, Project Manager, {c.VENDOR}. One report per two-week sprint. Fictional data.")
cum = 0
for _, r in sm.iterrows():
    s = int(r.Sprint); a, bl, nx = SN[s]; cum += ts[ts.Sprint == s].Cost_EUR.sum()
    doc.add_heading(f"Sprint {s}: {fmt(r.Sprint_Start)} to {fmt(r.Sprint_End)}", 1)
    tb = doc.add_table(rows=0, cols=2); tb.style = "Light Grid Accent 1"
    for k, v in [("Overall status", r.RAG_Status), ("Active phases", r.Active_Phases),
                 ("Story points", f"{r.Completed_Points} completed of {r.Committed_Points} committed"),
                 ("% complete", f"{r.Actual_Pct_Complete}% actual vs {r.Planned_Pct_Complete}% baseline plan"),
                 ("Defects", f"{r.Bugs_Raised} raised, {r.Bugs_Closed} closed, {r.Bugs_Open_End_Of_Sprint} open at sprint end"),
                 ("Effort", f"{r.Hours_Logged:,.1f} hours logged by {r.Team_Headcount} people"),
                 ("Labour cost to date", eur(cum))]:
        row = tb.add_row().cells; row[0].text = k; row[1].text = str(v)
    doc.add_paragraph("Progress this sprint", style="Heading 3")
    for i in a: doc.add_paragraph(i, style="List Bullet")
    doc.add_paragraph("Blockers and issues", style="Heading 3")
    for i in (bl or ["None reported"]): doc.add_paragraph(i, style="List Bullet")
    doc.add_paragraph("Next sprint focus", style="Heading 3"); doc.add_paragraph(nx)
doc.save(P("Sprint_Status_Reports.docx"))

# ================= 7. bug log
bugs.to_csv(P("BugLog.csv"), index=False)

# ================= 8. risk register
rk = pd.DataFrame([[r[0], c.s_start(r[1]) + timedelta(days=2), r[1], r[2], r[3], r[4], r[5], r[4] * r[5],
                    "High" if r[4] * r[5] >= 15 else "Medium" if r[4] * r[5] >= 8 else "Low", r[6], r[7], r[8], r[9]] for r in RISKS],
    columns=["Risk_ID","Date_Raised","Sprint_Raised","Category","Risk_Description","Likelihood_1to5","Impact_1to5","Risk_Score","Rating","Owner","Mitigation","Status_at_Closure","Materialised"])
with pd.ExcelWriter(P("Risk_Register.xlsx")) as x: rk.to_excel(x, sheet_name="Risk_Register", index=False)

# ================= 9. code quality
qcols = ["Sprint","Sprint_Start","Sprint_End","LOC_Added","LOC_Deleted","LOC_Total","Commits","PRs_Merged","Avg_PR_Review_Hours","Unit_Test_Coverage_Pct",
         "Build_Success_Rate_Pct","Static_Analysis_Critical_Issues","Code_Smells","Tech_Debt_Days","Defect_Density_per_KLOC","Bugs_Raised","Bugs_Closed",
         "Nightly_Pipeline_Success_Pct","Labelled_Signals_Cumulative","Classifier_Macro_F1","Launch_Model_AUC","Briefing_Factual_Accuracy_Pct"]
with pd.ExcelWriter(P("Code_Quality_Metrics.xlsx")) as x:
    sm[qcols].to_excel(x, sheet_name="Sprint_Quality_Metrics", index=False); rev.to_excel(x, sheet_name="Code_Review_Comments", index=False)
    bugs.groupby(["Module", "Severity"]).size().unstack(fill_value=0).reset_index().to_excel(x, sheet_name="Defects_by_Module", index=False)

# ================= 10. meeting notes
L = [f"{c.PROJECT} - MEETING NOTES (stand-ups, client calls, steering committees)", "Fictional project. Notes kept by the PM and BA, lightly edited.", "=" * 78, ""]
ev = [(m[0], 0, m) for m in MEETINGS]
for s in range(1, c.N_ACT + 1): ev.append((c.s_start(s) + timedelta(days=8 if s % 2 else 3), 1, s))
for d, kind, m in sorted(ev, key=lambda z: (z[0], z[1])):
    if kind == 0:
        L += [f"[{d.isoformat()}] {m[1].upper()}", f"Attendees: {m[2]}", m[3], ""]
    else:
        a, bl, nx = SN[m]; r = sm.iloc[m - 1]
        L += [f"[{d.isoformat()}] DAILY STAND-UP (Sprint {m})", f"Present: {r.Team_Headcount} team members. Sprint status {r.RAG_Status.lower()}.",
              "Done / in progress: " + "; ".join(x[0].lower() + x[1:] for x in a[:2]) + ".",
              "Blockers: " + ("; ".join(x[0].lower() + x[1:] for x in bl) if bl else "none") + ".",
              f"Open defects: {r.Bugs_Open_End_Of_Sprint}. Next: {nx[0].lower() + nx[1:]}.", ""]
open(P("Meeting_Notes.txt"), "w").write("\n".join(L))

# ================= 11. final outcome (pdf)
ss = getSampleStyleSheet(); H, B = ss["Heading2"], ss["BodyText"]
el = [Paragraph(f"{c.PROJECT} - Final Outcome Summary", ss["Title"]),
      Paragraph(f"Project closure report, {fmt(c.ACT_END)}. Prepared by {c.VENDOR} for {c.CLIENT}. Fictional project, synthetic data.", B), Spacer(1, 8)]
dn, df_, ds = (st.Status == "Done").sum(), (st.Status == "Deferred to Phase 2").sum(), (st.Status == "Descoped").sum()
rows = [["Dimension", "Planned", "Actual", "Result"],
        ["Go-live", fmt(c.GO_LIVE_PLAN), fmt(c.GO_LIVE_ACT), f"{SLIP_WEEKS} weeks late"],
        ["Project end", fmt(c.PLAN_END), fmt(c.ACT_END), f"{c.N_ACT} sprints vs {c.N_PLAN}"],
        ["Cost", eur(PLAN_TOT), eur(ACT_TOT), f"{OVER_PCT}% over baseline"],
        ["Effort (hours)", f"{D['plan'].Hours.sum():,.0f}", f"{ts.Hours.sum():,.0f}", f"{100 * (ts.Hours.sum() / D['plan'].Hours.sum() - 1):.0f}% over"],
        ["Scope (requirements)", f"{(st.Scope_Source == 'Baseline').sum()} baseline", f"{dn} delivered", f"{df_} deferred, {ds} descoped, {(st.Scope_Source != 'Baseline').sum()} added by CR"],
        ["Defects", "-", f"{len(bugs)} raised", f"{(bugs.Status == 'Open').sum()} open, {(bugs.Status == 'Deferred').sum()} deferred at closure"],
        ["Overall", "", "", "Delayed and over budget, reduced scope, in use"]]
t = Table(rows, colWidths=[95, 110, 110, 190]); t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey), ("FONTSIZE", (0, 0), (-1, -1), 8.5)]))
el += [t, Spacer(1, 10), Paragraph("Was it on time and on budget?", H),
       Paragraph(f"No. The project finished {SLIP_WEEKS} weeks after the baseline date and cost {eur(ACT_TOT)} against a baseline of {eur(PLAN_TOT)}. Go-live was re-baselined twice, on 3 July 2025 and 23 October 2025. Three change requests worth {eur(crs.Approved_Value_EUR.sum())} were approved, so the approved budget was {eur(APPROVED)}; the remaining {eur(ACT_TOT - APPROVED)} was absorbed by the vendor. The 8% contingency was used up by September 2025.", B),
       Paragraph("Business results (post go-live review, May 2026)", H)]
for x in ["Median signal to briefing cycle time fell from about 7 weeks to 5 working days. The 72 hour target was not met, mainly because every briefing now needs named human approval.",
          "Signals reviewed within one week rose from under 15% to 71% (target 70%).",
          "Signal classifier macro F1 0.88 (target 0.80). Launch model AUC 0.81 (target 0.75) on a backtest of only 38 launch events, so confidence intervals remain wide.",
          "Briefing factual accuracy 97% on the gold-standard set (target 95%). No unreviewed AI briefing reaches leadership.",
          "10 of 12 analysts use the signal inbox weekly; two therapeutic areas still run the old monthly report in parallel."]: el.append(Paragraph("- " + x, B))
el.append(Paragraph("What went wrong", H))
for x in ["Data fragmentation was underestimated. The proposal assumed 40 sources, discovery found 53, and drug and company aliases created about 30% duplicate signals. Ingestion finished 10 weeks late and was the largest single cost overrun.",
          "No labelled data and no ring-fenced analyst time. The 4,000 label target was reached in sprint 18 instead of sprint 12, which delayed the classifier by 12 weeks.",
          "Analyst resistance. Labelling sessions were poorly attended until the sponsor stepped in after the July steering committee.",
          "Key person loss. The lead ML engineer left in August 2025 and the role was vacant for one sprint, just as the launch model started.",
          "The pure ML launch model did not work on 38 events (AUC 0.61 to 0.64) and a leakage defect inflated early results. A hybrid rules plus ML approach was needed.",
          "Governance joined late. Incorrect regulatory dates in two generated briefings led to a release block, citation tracing and human approval (CR-02), and LLM cost at more than double plan.",
          "Sustained overtime in sprints 11 to 14, 20 to 22 and 27 to 29 coincided with lower build stability, slower code review and a higher defect backlog."]: el.append(Paragraph("- " + x, B))
el.append(Paragraph("What went well", H))
for x in ["KPIs were defined in discovery, which the 2024 dashboard project never did, so progress and value could be measured.",
          "The hybrid launch model matched how analysts reason and won their trust.", "Entity resolution turned out to be a reusable asset for other CI work.",
          "Human-in-the-loop approval and audit trail resolved the governance concern and are now the client standard for AI outputs.",
          "UAT was run by the analysts themselves, which helped adoption."]: el.append(Paragraph("- " + x, B))
el.append(Paragraph("Deferred to Phase 2", H))
el.append(Paragraph("; ".join(st[st.Status != "Done"].User_Story.tolist()) + ".", B))
SimpleDocTemplate(P("Final_Outcome_Summary.pdf"), pagesize=A4, leftMargin=45, rightMargin=45, topMargin=40, bottomMargin=40).build(el)

# ================= readme / backstory
open(P("README_Backstory.txt"), "w").write(f"""{c.PROJECT} - synthetic software project data set (FICTIONAL)
Course project: AI-based Software Project Outcome Prediction Model. Folder: Proj 2 - Raj-Swaraj.

BACKSTORY
{c.VENDOR} (fictional vendor) built {c.PROJECT} for {c.CLIENT} (fictional pharma client). It is an AI/ML data platform plus web
app that detects competitor signals, scores launch probability, drafts GenAI briefings and alerts leadership.
Scrum, 2 week sprints. Planned {fmt(c.START)} to {fmt(c.PLAN_END)} ({c.N_PLAN} sprints). Actual end {fmt(c.ACT_END)} ({c.N_ACT} sprints).
Outcome: {SLIP_WEEKS} weeks late, {OVER_PCT}% over budget ({eur(PLAN_TOT)} planned, {eur(ACT_TOT)} actual), reduced scope.
Root causes: 53 sources instead of 40, entity duplicates, late licence, too little labelled data, analyst resistance,
lead ML engineer resignation, weak pure-ML launch model, GenAI hallucinated dates and late governance.

OUTCOME LABELS (for the prediction model)
on_time = 0 | on_budget = 0 | schedule_slip_weeks = {SLIP_WEEKS} | schedule_slip_pct = {100 * SLIP_WEEKS / (c.N_PLAN * 2):.1f}
cost_overrun_pct = {OVER_PCT} | scope_delivered_pct = {100 * dn / len(st):.1f} | outcome_class = Delayed and over budget

FILES
{c.PROJECT}_Project_Overview.docx          name, domain, client, team, dates, tech stack
{c.PROJECT}_Requirements_UserStories.xlsx  {len(st)} requirements, priority, points, planned vs actual sprint, status
{c.PROJECT}_Project_Plan_Timeline.xlsx     phases and milestones planned vs actual, baseline history, sprint calendar
{c.PROJECT}_Timesheet.csv                  {len(ts)} rows, hours per person per week per task
{c.PROJECT}_Budget_CostSheet.xlsx          planned vs actual by phase, monthly burn, change requests, rate card
{c.PROJECT}_Sprint_Status_Reports.docx     {c.N_ACT} sprint reports with progress, blockers, % complete
{c.PROJECT}_Sprint_Metrics.csv             one row per sprint, all numeric signals
{c.PROJECT}_BugLog.csv                     {len(bugs)} defects
{c.PROJECT}_Risk_Register.xlsx             {len(RISKS)} risks
{c.PROJECT}_Code_Quality_Metrics.xlsx      LOC, coverage, build, model metrics, {len(rev)} code review comments
{c.PROJECT}_Meeting_Notes.txt              stand-ups, client calls, steering committees
{c.PROJECT}_Final_Outcome_Summary.pdf      closure report
{c.PROJECT}_generator_core.py / _generator_write.py   reproducible generator (seed {c.SEED})

NOTES
All names of companies and people are invented. Public bodies and public data sources (EMA, ESMO, ClinicalTrials.gov, PubMed)
are named only as data sources. Actual labour cost in the budget equals timesheet hours x rate card exactly.
""")
shutil.copy("ps_core.py", P("generator_core.py")); shutil.copy("ps_write.py", P("generator_write.py"))
print("done", PLAN_TOT, ACT_TOT, OVER_PCT, SLIP_WEEKS, PEAK)
