PharmaSignal - synthetic software project data set (FICTIONAL)
Course project: AI-based Software Project Outcome Prediction Model. Folder: Proj 2 - Raj-Swaraj.

BACKSTORY
Northlight Insight Partners (fictional vendor) built PharmaSignal for Jorvik Pharma AG (fictional pharma client). It is an AI/ML data platform plus web
app that detects competitor signals, scores launch probability, drafts GenAI briefings and alerts leadership.
Scrum, 2 week sprints. Planned 06 Jan 2025 to 05 Dec 2025 (24 sprints). Actual end 27 Feb 2026 (30 sprints).
Outcome: 12 weeks late, 24.1% over budget (EUR 2,025,560 planned, EUR 2,512,968 actual), reduced scope.
Root causes: 53 sources instead of 40, entity duplicates, late licence, too little labelled data, analyst resistance,
lead ML engineer resignation, weak pure-ML launch model, GenAI hallucinated dates and late governance.

OUTCOME LABELS (for the prediction model)
on_time = 0 | on_budget = 0 | schedule_slip_weeks = 12 | schedule_slip_pct = 25.0
cost_overrun_pct = 24.1 | scope_delivered_pct = 93.5 | outcome_class = Delayed and over budget

FILES
PharmaSignal_Project_Overview.docx          name, domain, client, team, dates, tech stack
PharmaSignal_Requirements_UserStories.xlsx  92 requirements, priority, points, planned vs actual sprint, status
PharmaSignal_Project_Plan_Timeline.xlsx     phases and milestones planned vs actual, baseline history, sprint calendar
PharmaSignal_Timesheet.csv                  2106 rows, hours per person per week per task
PharmaSignal_Budget_CostSheet.xlsx          planned vs actual by phase, monthly burn, change requests, rate card
PharmaSignal_Sprint_Status_Reports.docx     30 sprint reports with progress, blockers, % complete
PharmaSignal_Sprint_Metrics.csv             one row per sprint, all numeric signals
PharmaSignal_BugLog.csv                     372 defects
PharmaSignal_Risk_Register.xlsx             22 risks
PharmaSignal_Code_Quality_Metrics.xlsx      LOC, coverage, build, model metrics, 183 code review comments
PharmaSignal_Meeting_Notes.txt              stand-ups, client calls, steering committees
PharmaSignal_Final_Outcome_Summary.pdf      closure report
PharmaSignal_generator_core.py / _generator_write.py   reproducible generator (seed 2804)

NOTES
All names of companies and people are invented. Public bodies and public data sources (EMA, ESMO, ClinicalTrials.gov, PubMed)
are named only as data sources. Actual labour cost in the budget equals timesheet hours x rate card exactly.
