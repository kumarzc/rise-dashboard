"""PharmaSignal synthetic project data - core tables.
All data is fictional. Single seed so every artifact is reproducible and consistent."""
import numpy as np, pandas as pd
from datetime import date, timedelta

SEED = 2804
rng = np.random.default_rng(SEED)

PROJECT = "PharmaSignal"
VENDOR = "Northlight Insight Partners"
CLIENT = "Jorvik Pharma AG"
START = date(2025, 1, 6)
N_PLAN, N_ACT = 24, 30          # sprints (2 weeks each)
PLAN_END = START + timedelta(days=14 * N_PLAN - 3)   # Fri 5 Dec 2025
ACT_END = START + timedelta(days=14 * N_ACT - 3)     # Fri 27 Feb 2026
GO_LIVE_PLAN = date(2025, 12, 2)
GO_LIVE_ACT = date(2026, 2, 24)

def s_start(s): return START + timedelta(days=14 * (s - 1))
def s_end(s): return s_start(s) + timedelta(days=11)

# ---------------- phases: (id, name, plan_from, plan_to, act_from, act_to)
PHASES = [
    ("P1", "Discovery & Workflow Design", 1, 2, 1, 3),
    ("P2", "Data Ingestion & Integration", 3, 9, 4, 14),
    ("P3", "Signal Detection & Classification", 7, 12, 10, 18),
    ("P4", "Launch Probability Scoring (ML)", 11, 16, 15, 23),
    ("P5", "GenAI Briefing Synthesis", 14, 19, 19, 26),
    ("P6", "Alerting, Approval Workflow & UI", 16, 21, 21, 27),
    ("P7", "UAT, Validation & Compliance", 21, 23, 27, 29),
    ("P8", "Go-Live & Hypercare", 24, 24, 30, 30),
]
PH_NAME = {p[0]: p[1] for p in PHASES}
PH_NAME["PM"] = "Project Management & Governance"
def active(s, plan=False):
    return [p[0] for p in PHASES if (p[2] <= s <= p[3] if plan else p[4] <= s <= p[5])]

# ---------------- team: id, name, role, rate, eligible phases, actual alloc[(from,to,fte)], planned alloc
ALL = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
TEAM = [
 ("NIP-01", "Meera Kulkarni", "Project Manager / Scrum Master", 95, ["PM"], [(1,30,1.0)], [(1,24,1.0)]),
 ("NIP-02", "Tobias Lindqvist", "Solution Architect", 120, ALL, [(1,6,1.0),(7,30,0.5)], [(1,6,1.0),(7,24,0.5)]),
 ("NIP-03", "Ananya Rao", "Business Analyst", 80, ["P1","P3","P6","P7","P8"], [(1,6,1.0),(7,26,0.5),(27,30,1.0)], [(1,4,1.0),(5,20,0.6),(21,24,1.0)]),
 ("NIP-04", "Rohit Bansal", "Lead Data Engineer", 90, ["P1","P2","P3","P7","P8"], [(1,20,1.0),(21,30,0.5)], [(1,16,1.0),(17,24,0.5)]),
 ("NIP-05", "Farah Siddiqui", "Data Engineer", 70, ["P2","P3","P7"], [(4,21,1.0)], [(3,18,1.0)]),
 ("NIP-06", "Lukas Brandt", "Data Engineer", 70, ["P2","P3"], [(6,15,1.0)], []),
 ("NIP-07", "Ines Moreau", "Lead ML Engineer", 110, ["P1","P3","P4","P7"], [(2,15,1.0)], [(2,24,1.0)]),
 ("NIP-08", "Deepak Nair", "ML Engineer", 85, ["P3","P4","P7"], [(7,30,1.0)], [(7,22,1.0)]),
 ("NIP-09", "Sofia Castellano", "NLP / GenAI Engineer", 90, ["P3","P5","P7"], [(11,30,1.0)], [(11,24,1.0)]),
 ("NIP-10", "Arjun Mehta", "Backend Developer", 75, ["P2","P5","P6","P7","P8"], [(4,30,1.0)], [(3,24,1.0)]),
 ("NIP-11", "Priya Venkataraman", "Frontend Developer", 70, ["P6","P7","P8"], [(12,30,1.0)], [(13,24,1.0)]),
 ("NIP-12", "Jonas Weber", "DevOps / MLOps Engineer", 85, ALL, [(2,30,0.8)], [(2,24,0.8)]),
 ("NIP-13", "Neha Joshi", "QA Lead", 70, ALL, [(4,30,1.0)], [(4,24,1.0)]),
 ("NIP-14", "Emil Novak", "QA Engineer", 55, ALL, [(16,30,1.0)], []),
 ("NIP-15", "Karthik Subramanian", "Lead ML Engineer", 110, ["P3","P4","P5","P7","P8"], [(17,30,1.0)], []),
]
CLIENT_TEAM = [
 ("Dr. Helena Voss", "Head of EMEA Competitive Intelligence (Sponsor)"),
 ("Marcus Thielen", "CI Manager (Product Owner)"),
 ("Claire Dubois", "Director, Strategic Intelligence"),
 ("Stefan Krueger", "IT Data Governance Lead"),
 ("Oksana Petrenko", "Senior CI Analyst, Oncology (UAT lead)"),
 ("Daniel Ferreira", "CI Analyst, Immunology"),
]
RATE = {t[0]: t[3] for t in TEAM}
NAME = {t[0]: t[1] for t in TEAM}
ROLE = {t[0]: t[2] for t in TEAM}
def fte(alloc, s):
    for a, b, f in alloc:
        if a <= s <= b: return f
    return 0.0
def on_team(tid, s):
    t = next(x for x in TEAM if x[0] == tid); return fte(t[5], s) > 0

# ---------------- bug volume per sprint (drives defect-fixing effort too)
BUGS_PER_SPRINT = [0,0,2,5,8,11,14,18,19,17,16,15,14,12,11,12,13,14,15,17,18,16,13,11,9,6,22,24,15,5]
CRUNCH = {11:1.08,12:1.12,13:1.12,14:1.08,20:1.10,21:1.12,22:1.10,27:1.12,28:1.15,29:1.10}

TASKS = {
 "P1": ["Stakeholder workshops", "Current-state workflow mapping", "Source inventory", "Architecture design", "KPI definition"],
 "P2": ["Connector development", "Data model build", "Pipeline orchestration", "Schema drift handling", "Entity resolution", "Historical backfill", "Data quality rules"],
 "P3": ["Labelling support", "Classifier training", "Entity extraction", "Evaluation runs", "Multilingual handling", "Model registry setup"],
 "P4": ["Launch dataset curation", "Feature engineering", "Model training", "Backtesting", "Calibration", "Scoring API"],
 "P5": ["Retrieval layer", "Prompt orchestration", "Guardrails and fact checks", "Citation tracing", "Briefing evaluation", "Export module"],
 "P6": ["Rules engine", "Approval workflow", "UI screens", "RBAC and SSO", "Audit trail", "KPI dashboard"],
 "P7": ["UAT support", "Performance tuning", "Security remediation", "Validation documentation", "Training sessions"],
 "P8": ["Cutover", "Hypercare", "Knowledge transfer"],
 "PM": ["Sprint planning and tracking", "Status reporting", "Client and steering management", "Risk and budget control"],
}
QA_TASKS = ["Test design", "Test execution", "Regression testing", "Test automation"]
OPS_TASKS = ["CI/CD pipeline", "Environment setup", "Monitoring", "Release management"]

def r05(x): return round(x * 2) / 2

def build_timesheet():
    rows = []
    for w in range(N_ACT * 2):
        s = w // 2 + 1
        wk = START + timedelta(days=7 * w)
        hol = 1.0
        if wk in (date(2025,12,22), date(2025,12,29)): hol = 0.4
        elif wk in (date(2025,4,21), date(2025,6,9), date(2025,4,14)): hol = 0.8
        act = active(s)
        for tid, name, role, rate, elig, alloc, _ in TEAM:
            f = fte(alloc, s)
            if f == 0: continue
            hrs = 40 * f * CRUNCH.get(s, 1.0) * hol + rng.normal(0, 1.5)
            note = ""
            if hol == 1.0 and rng.random() < 0.06:
                off = rng.choice([8, 16, 24]); hrs -= off * f; note = f"{off}h leave"
            hrs = max(r05(hrs), 4.0)
            if elig == ["PM"]:
                parts = rng.dirichlet([3, 2, 2, 1.5]) * hrs
                for tk, h in zip(TASKS["PM"], parts):
                    if r05(h) > 0: rows.append([wk, s, tid, name, role, "PM", tk, r05(h), note])
                continue
            cer = r05(hrs * rng.uniform(0.08, 0.12))
            rows.append([wk, s, tid, name, role, "PM", "Scrum ceremonies and meetings", cer, note])
            rest = hrs - cer
            ph = [p for p in act if p in elig] or act
            is_qa, is_ops = "QA" in role, "DevOps" in role
            builder = not (is_qa or is_ops or "Architect" in role or "Analyst" in role)
            if builder:
                dshare = min(0.35, BUGS_PER_SPRINT[s - 1] / 70) * rng.uniform(0.8, 1.2)
                d = r05(rest * dshare)
                if d > 0:
                    rows.append([wk, s, tid, name, role, ph[0], "Defect fixing and rework", d, ""])
                    rest -= d
            wts = rng.dirichlet([2.0] * len(ph)) * rest
            for p, h in zip(ph, wts):
                h = r05(h)
                if h <= 0: continue
                pool = QA_TASKS if is_qa else OPS_TASKS if is_ops else TASKS[p]
                rows.append([wk, s, tid, name, role, p, str(rng.choice(pool)), h, ""])
    df = pd.DataFrame(rows, columns=["Week_Start","Sprint","Employee_ID","Employee_Name","Role","Phase_ID","Task","Hours","Notes"])
    df["Phase"] = df.Phase_ID.map(PH_NAME)
    df["Rate_EUR_per_Hour"] = df.Employee_ID.map(RATE)
    df["Cost_EUR"] = df.Hours * df.Rate_EUR_per_Hour
    return df[["Week_Start","Sprint","Employee_ID","Employee_Name","Role","Phase_ID","Phase","Task","Hours","Rate_EUR_per_Hour","Cost_EUR","Notes"]]

def build_planned_effort():
    rows = []
    for w in range(N_PLAN * 2):
        s = w // 2 + 1; act = active(s, plan=True)
        for tid, name, role, rate, elig, _, palloc in TEAM:
            f = fte(palloc, s)
            if f == 0: continue
            hrs = 40 * f
            if elig == ["PM"]:
                rows.append([w, s, tid, "PM", hrs]); continue
            rows.append([w, s, tid, "PM", hrs * 0.10])
            ph = [p for p in act if p in elig] or act
            for p in ph: rows.append([w, s, tid, p, hrs * 0.90 / len(ph)])
    df = pd.DataFrame(rows, columns=["w","Sprint","Employee_ID","Phase_ID","Hours"])
    df["Cost_EUR"] = df.Hours * df.Employee_ID.map(RATE)
    return df

# ---------------- requirements / user stories
# (title, points, priority, status_override, cr)
E = {
"P1": [("Map current CI workflow across 12 analysts and hand-off points",5,"Must"),
       ("Inventory of competitive signal sources (assumed 40, found 53)",5,"Must"),
       ("Define success KPIs: cycle time, review coverage, forecast accuracy",3,"Must"),
       ("Data governance and compliance assessment",5,"Must"),
       ("Target architecture and environment design",8,"Must"),
       ("Signal taxonomy v1 (clinical, regulatory, congress, patent, financial)",5,"Must"),
       ("Labelling guideline for CI analysts",3,"Should"),
       ("Product backlog and release plan baseline",3,"Must")],
"P2": [("Connector: ClinicalTrials.gov registry feed",5,"Must"),
       ("Connector: EU clinical trials register (CTIS)",8,"Must"),
       ("Raw landing zone and bronze/silver/gold data model",8,"Must"),
       ("Connector: EMA regulatory submissions and CHMP agendas",8,"Must"),
       ("Scheduler and nightly orchestration",5,"Must"),
       ("Connector: scientific publications (PubMed)",5,"Must"),
       ("Connector: congress abstract PDFs (ESMO, ASCO, EHA)",13,"Must"),
       ("Connector: patent filings (EPO)",8,"Should"),
       ("Connector: company financial disclosures and press releases",8,"Must"),
       ("Schema drift detection and alerting",5,"Should"),
       ("Connector: licensed pipeline database (MedLexa)",13,"Must"),
       ("Deduplication of signals across sources",8,"Must"),
       ("Entity resolution service for drug, company and trial aliases",13,"Must",None,"CR-01"),
       ("Connector: national HTA bodies (G-BA, HAS, AEMPS)",8,"Should"),
       ("Data quality rules and reconciliation dashboard",5,"Must"),
       ("Source metadata and lineage capture",5,"Should"),
       ("Backfill of 36 months of historical signals",8,"Must"),
       ("Ingestion monitoring and retry handling",3,"Must"),
       ("Connector: internal analyst notes repository export",5,"Could"),
       ("Long-tail source connectors batch 2 (14 low-volume sources)",13,"Could","Deferred to Phase 2")],
"P3": [("Labelling tool for analysts",5,"Must"),
       ("Baseline signal type classifier",8,"Must"),
       ("Therapeutic area tagging",5,"Must"),
       ("Named entity extraction (asset, sponsor, indication, phase)",8,"Must"),
       ("Relevance and priority scoring of signals",8,"Must"),
       ("Classifier evaluation harness and confusion reports",3,"Must"),
       ("Multilingual handling (German, French, Spanish sources)",8,"Should"),
       ("Noise filter for duplicate press coverage",5,"Should"),
       ("Model registry and versioning",3,"Must"),
       ("Signal detail API",5,"Must"),
       ("Active learning loop for analyst corrections",8,"Should"),
       ("Classifier drift monitoring",5,"Could","Deferred to Phase 2"),
       ("Labelled training set of 4,000 signals complete",8,"Must")],
"P4": [("Historical launch event dataset (EMEA, 2015 onwards)",8,"Must"),
       ("Feature engineering: trial milestone to filing lag",8,"Must"),
       ("Feature engineering: regulatory pathway and designation flags",5,"Must"),
       ("Launch window prediction model v1 (gradient boosting)",13,"Must"),
       ("Backtesting framework against known launches",8,"Must"),
       ("Expert prior elicitation from CI analysts",5,"Should"),
       ("Hybrid rules plus ML scoring (re-plan after low AUC)",13,"Must",None,"CR-03"),
       ("Country-level launch sequencing: Germany, France, Spain",8,"Must"),
       ("Confidence intervals and calibration",5,"Must"),
       ("Model explainability (SHAP drivers per prediction)",5,"Should"),
       ("Scoring API and batch scoring job",5,"Must"),
       ("Model validation pack for governance board",5,"Must"),
       ("Country-level models for Italy and UK",8,"Could","Deferred to Phase 2")],
"P5": [("Briefing template design with CI leadership",3,"Must"),
       ("Retrieval layer over curated signals",8,"Must"),
       ("Prompt orchestration for briefing synthesis",8,"Must"),
       ("Evaluation set of 120 gold-standard briefings",5,"Must"),
       ("Hallucination guardrails and date/fact verification checks",8,"Must"),
       ("Citation tracing to source documents",8,"Must",None,"CR-02"),
       ("Human-in-the-loop approval before release",8,"Must",None,"CR-02"),
       ("Analyst edit and feedback capture",5,"Should"),
       ("LLM cost monitoring and token budgets",3,"Should"),
       ("Briefing export to PDF and PowerPoint",5,"Must"),
       ("Query assistant for ad hoc analyst questions",8,"Should"),
       ("Briefing tone and style configuration per audience",3,"Could","Descoped")],
"P6": [("Exception rules engine for leadership alerts",8,"Must"),
       ("Role-based access control and SSO",5,"Must"),
       ("Signal inbox and triage screen",8,"Must"),
       ("Approval routing workflow (analyst, CI manager, director)",8,"Must"),
       ("Email alert delivery",3,"Must"),
       ("Asset-level launch timeline view",8,"Must"),
       ("Briefing review and approve screen",5,"Must"),
       ("Audit trail of decisions and approvals",5,"Must"),
       ("Alert threshold configuration by therapeutic area",3,"Should"),
       ("Dashboard: cycle time and review coverage KPIs",5,"Must"),
       ("User preferences and therapeutic area subscriptions",3,"Should"),
       ("MS Teams alert integration",5,"Could","Deferred to Phase 2"),
       ("Mobile responsive layout for leadership view",5,"Could","Descoped")],
"P7": [("UAT plan and scripts with 12 analysts",5,"Must"),
       ("Data protection impact assessment",3,"Must"),
       ("Performance tuning of nightly ingestion",8,"Must"),
       ("UAT defect triage and fixes, cycle 1",8,"Must"),
       ("Security penetration test and remediation",8,"Must"),
       ("Computer system validation documentation",8,"Must"),
       ("UAT defect triage and fixes, cycle 2",8,"Must"),
       ("Analyst training and change management sessions",5,"Must"),
       ("Disaster recovery and backup test",3,"Should")],
"P8": [("Production cutover and runbook",5,"Must"),
       ("Hypercare support and knowledge transfer",5,"Must"),
       ("Operations handover to client IT",3,"Must"),
       ("Phase 2 backlog and lessons learned",2,"Should")],
}
OPP = {"P1":"Foundation","P2":"Opp 1: Automated signal detection","P3":"Opp 1: Automated signal detection",
       "P4":"Opp 2: ML launch probability scoring","P5":"Opp 3: GenAI briefing synthesis",
       "P6":"Opp 4: Exception-based alerting","P7":"Foundation","P8":"Foundation"}
OWNER = {"P1":"NIP-03","P2":"NIP-04","P3":"NIP-09","P4":"NIP-08","P5":"NIP-09","P6":"NIP-10","P7":"NIP-13","P8":"NIP-01"}

def build_stories():
    rows = []; n = 0
    for pid, _, pf, pt, af, at in PHASES:
        items = E[pid]; k = len(items)
        for i, it in enumerate(items):
            n += 1
            title, pts, pri = it[0], it[1], it[2]
            st = it[3] if len(it) > 3 and it[3] else "Done"
            cr = it[4] if len(it) > 4 else ""
            plan_s = "" if cr else int(round(pf + (pt - pf) * i / max(k - 1, 1)))
            act_s = int(round(af + (at - af) * i / max(k - 1, 1))) if st == "Done" else ""
            rows.append([f"REQ-{n:03d}", pid, PH_NAME[pid], OPP[pid], title, pri, pts, plan_s,
                         s_end(plan_s) if plan_s else "", act_s, s_end(act_s) if act_s else "", st,
                         NAME[OWNER[pid]], f"Added via {cr}" if cr else "Baseline"])
    return pd.DataFrame(rows, columns=["Req_ID","Phase_ID","Epic","Business_Opportunity","User_Story","Priority","Story_Points",
        "Planned_Sprint","Planned_Completion","Actual_Sprint","Actual_Completion","Status","Owner","Scope_Source"])

# ---------------- bug log
MODS = {"P1":["Infra / DevOps"],
 "P2":["Ingestion Connectors","Ingestion Connectors","Entity Resolution","Data Quality","Infra / DevOps"],
 "P3":["Signal Classifier","Signal Classifier","Entity Resolution","API / Backend"],
 "P4":["Launch Probability Model","Launch Probability Model","API / Backend"],
 "P5":["Briefing Generator (GenAI)","Briefing Generator (GenAI)","API / Backend"],
 "P6":["Alerting & Workflow","Web UI","Web UI","API / Backend"],
 "P7":["Web UI","Ingestion Connectors","Alerting & Workflow","Briefing Generator (GenAI)","Infra / DevOps","Data Quality"],
 "P8":["Infra / DevOps","Web UI"]}
BUG_T = {
 "Ingestion Connectors":["{src} connector fails on pagination beyond page {n}","{src} feed returns duplicate records after retry","Nightly run times out on {src} source","Date parsing error for {src} records with partial dates","{src} connector drops records with non-ASCII characters","Rate limit from {src} not handled, job aborts","Congress abstract PDF table extraction garbles author list","{src} schema change breaks silver layer load"],
 "Entity Resolution":["Drug alias not matched to asset master (code name vs INN)","Two sponsors merged incorrectly after acquisition record","Trial ID variants (NCT vs EudraCT) create duplicate assets","Company subsidiary not rolled up to parent","Brand name in German source not linked to asset","Resolution confidence score missing for new assets"],
 "Data Quality":["Reconciliation count mismatch between bronze and silver for {src}","Null indication on {n} percent of ingested trial records","Duplicate signals not flagged across press and registry sources","Lineage record missing for backfilled signals","Phase field shows 'Phase 2/3' inconsistently across sources"],
 "Signal Classifier":["Regulatory filings misclassified as financial disclosure","Therapeutic area tag wrong for basket trials","Low recall on French language signals","Priority score saturates at 1.0 for congress abstracts","Classifier returns empty label for very short signals","Model version not recorded on prediction output","Entity extraction misses combination regimens"],
 "Launch Probability Model":["Predicted launch window earlier than filing date","Calibration off for orphan designation assets","Country sequencing puts Spain before Germany for all assets","Batch scoring job skips assets with missing phase 3 end date","Confidence interval wider than 36 months for late-stage assets","SHAP drivers not returned for hybrid rule overrides","Backtest leaks post-approval features into training set"],
 "Briefing Generator (GenAI)":["Briefing states incorrect PDUFA or CHMP date not in sources","Citation links to wrong source document","Briefing omits highest priority signal for the asset","Generated summary exceeds two-page template","Token limit exceeded for assets with more than {n} signals","Competitor name hallucinated in executive summary","PowerPoint export loses citation footnotes","Guardrail blocks valid briefing due to date format"],
 "Alerting & Workflow":["Alert fired twice for same threshold breach","Approval request not routed when CI manager is out of office","Alert threshold change not applied until restart","Director approval step skipped for high priority briefings","Audit trail missing reject reason","Email alert sent to deactivated user"],
 "Web UI":["Signal inbox filter by therapeutic area resets on refresh","Launch timeline view misaligned for assets with multiple indications","Approve button enabled for read-only role","Slow load of signal inbox with more than {n} signals","Briefing review screen does not show tracked edits","Date picker uses US format in German locale","KPI dashboard cycle time tile shows negative value","Export button unresponsive in Edge"],
 "API / Backend":["Signal detail API returns 500 for archived assets","Scoring API timeout above {n} concurrent requests","Pagination token invalid after re-index","SSO token refresh fails after 60 minutes","API returns stale briefing after re-approval"],
 "Infra / DevOps":["CI pipeline fails intermittently on integration tests","Staging environment out of disk during backfill","Secrets rotation breaks scheduler","Model artefact not promoted from staging to production","Monitoring alert storm from nightly job retries"],
}
SRCS = ["ClinicalTrials.gov","CTIS","EMA","PubMed","EPO","MedLexa","G-BA","HAS","press release","congress abstract"]
MOD_OWNER = {"Ingestion Connectors":["NIP-04","NIP-05","NIP-06"],"Entity Resolution":["NIP-04","NIP-06","NIP-09"],
 "Data Quality":["NIP-05","NIP-04"],"Signal Classifier":["NIP-07","NIP-08","NIP-09","NIP-15"],
 "Launch Probability Model":["NIP-07","NIP-08","NIP-15"],"Briefing Generator (GenAI)":["NIP-09","NIP-15","NIP-10"],
 "Alerting & Workflow":["NIP-10","NIP-11"],"Web UI":["NIP-11","NIP-10"],"API / Backend":["NIP-10"],"Infra / DevOps":["NIP-12"]}
ROOT = ["Coding error","Requirement gap","Source data issue","Environment / configuration","Integration / interface","Model behaviour","Test data"]

def build_bugs():
    rows = []; n = 0
    for s in range(1, N_ACT + 1):
        for _ in range(BUGS_PER_SPRINT[s - 1]):
            n += 1
            ph = str(rng.choice(active(s))); mod = str(rng.choice(MODS[ph]))
            title = str(rng.choice(BUG_T[mod])).format(src=rng.choice(SRCS), n=int(rng.choice([5, 10, 20, 50, 200, 500])))
            sev = str(rng.choice(["Critical","High","Medium","Low"], p=[0.06,0.22,0.45,0.27]))
            raised = s_start(s) + timedelta(days=int(rng.choice([0,1,2,3,4,7,8,9,10,11])))
            uat = 27 <= s <= 29
            env = "UAT" if uat and rng.random() < 0.7 else str(rng.choice(["Dev","Test","Staging"], p=[0.25,0.5,0.25])) if s < 30 else "Production"
            if env == "UAT": rep = str(rng.choice(["Oksana Petrenko (client)","Daniel Ferreira (client)","Marcus Thielen (client)","CI analyst group (client)"]))
            elif env == "Production": rep = "Hypercare monitoring"
            else:
                qa = [q for q in ("NIP-13","NIP-14") if on_team(q, s)]
                cands = [NAME[q] for q in qa] * 3 + [NAME[t] for t in MOD_OWNER[mod] if on_team(t, s)] + ["Automated monitoring"]
                rep = str(rng.choice(cands))
            own = [t for t in MOD_OWNER[mod] if on_team(t, s)] or ["NIP-02"]
            assg = NAME[str(rng.choice(own))]
            lo, hi = {"Critical":(1,5),"High":(2,12),"Medium":(3,28),"Low":(5,60)}[sev]
            days = int(rng.integers(lo, hi + 1) * CRUNCH.get(s, 1.0) ** 3)
            fixed = raised + timedelta(days=days)
            if fixed.weekday() >= 5: fixed += timedelta(days=7 - fixed.weekday())
            r = rng.random(); status, res = "Closed", "Fixed"
            if r < 0.05: res = "Duplicate"; fixed = raised + timedelta(days=int(rng.integers(0, 4)))
            elif r < 0.09: res = "Not a defect / works as designed"; fixed = raised + timedelta(days=int(rng.integers(1, 6)))
            elif r < 0.17 and sev in ("Medium","Low") and s >= 15: status, res, fixed = "Deferred", "Deferred to Phase 2", None
            if fixed and fixed > ACT_END:
                status, res, fixed = ("Open", "", None) if sev in ("Medium","Low") else ("Closed", "Fixed", ACT_END - timedelta(days=int(rng.integers(0, 3))))
            if fixed and fixed < raised: fixed = raised
            rows.append([f"PS-BUG-{n:04d}", title, mod, PH_NAME[ph], sev, env, s, raised, fixed if fixed else "",
                         (fixed - raised).days if fixed else "", status, res, rep, assg,
                         str(rng.choice(ROOT)) if res == "Fixed" else ""])
    return pd.DataFrame(rows, columns=["Bug_ID","Summary","Module","Phase","Severity","Environment","Sprint_Raised","Date_Raised",
        "Date_Fixed","Days_To_Fix","Status","Resolution","Reported_By","Assigned_To","Root_Cause"])

# ---------------- sprint metrics & code quality
RAG = "G G G G A A A A A R R R R R A A A A R R R R A A A A A A G G".split()
SAYDO = [1,1,.9,.95,.85,.8,.75,.7,.7,.65,.6,.6,.65,.7,.8,.8,.85,.8,.7,.65,.65,.7,.8,.85,.9,.9,.85,.8,.9,1]
COV = [None,None,35,41,46,49,52,51,49,50,48,47,50,54,57,60,62,63,61,60,62,65,68,70,72,73,75,77,78,79]
F1 = {11:.58,12:.63,13:.66,14:.69,15:.71,16:.75,17:.79,18:.82,19:.84,20:.85,21:.86,22:.86,23:.87,24:.87,25:.87,26:.88,27:.88,28:.88,29:.88,30:.88}
AUC = {16:.61,17:.64,18:.63,19:.66,20:.70,21:.73,22:.76,23:.78,24:.79,25:.80,26:.80,27:.81,28:.81,29:.81,30:.81}
BACC = {20:81,21:84,22:88,23:91,24:94,25:95,26:96,27:96.5,28:97,29:97,30:97}
LABELLED = {10:300,11:650,12:1100,13:1500,14:1950,15:2400,16:2900,17:3500,18:4050}

def build_sprint_metrics(stories, bugs, ts):
    base = stories[stories.Scope_Source == "Baseline"]
    done = stories[stories.Status == "Done"]
    tot_base, tot_done = base.Story_Points.sum(), done.Story_Points.sum()
    rows = []; loc = 0; cb = cd = 0
    for s in range(1, N_ACT + 1):
        comp = int(done[done.Actual_Sprint == s].Story_Points.sum())
        commit = int(round(comp / SAYDO[s - 1])) if comp else 0
        cb += int(base[base.Planned_Sprint == s].Story_Points.sum()); cd += comp
        b = bugs[bugs.Sprint_Raised == s]
        closed = bugs[(bugs.Date_Fixed != "") & bugs.Date_Fixed.apply(lambda d: d != "" and s_start(s) <= d <= s_start(s) + timedelta(days=13))]
        open_end = int(((bugs.Date_Raised <= s_end(s) + timedelta(days=2)) & bugs.Date_Fixed.apply(lambda d: d == "" or d > s_end(s) + timedelta(days=2))).sum())
        hrs = ts[ts.Sprint == s].Hours.sum(); hc = ts[ts.Sprint == s].Employee_ID.nunique()
        coding = s >= 3
        add = int(max(0, comp * 210 + rng.normal(900, 350))) if coding else 0
        dele = int(add * rng.uniform(0.18, 0.4)) if coding else 0
        loc += add - dele
        crunch = s in CRUNCH
        rows.append(dict(Sprint=s, Sprint_Start=s_start(s), Sprint_End=s_end(s), Active_Phases="; ".join(PH_NAME[p] for p in active(s)),
            RAG_Status={"G":"Green","A":"Amber","R":"Red"}[RAG[s - 1]], Team_Headcount=hc, Hours_Logged=hrs,
            Committed_Points=commit, Completed_Points=comp, Say_Do_Ratio=round(comp / commit, 2) if commit else "",
            Planned_Pct_Complete=round(100 * min(cb / tot_base, 1), 1), Actual_Pct_Complete=round(100 * cd / tot_done, 1),
            Bugs_Raised=len(b), Bugs_Closed=len(closed), Bugs_Open_End_Of_Sprint=open_end,
            Critical_High_Raised=int(b.Severity.isin(["Critical","High"]).sum()),
            LOC_Added=add, LOC_Deleted=dele, LOC_Total=loc,
            Commits=int(add / rng.uniform(55, 80)) if coding else 0, PRs_Merged=int(add / rng.uniform(260, 380)) if coding else 0,
            Avg_PR_Review_Hours=round(rng.uniform(22, 40) if crunch else rng.uniform(8, 20), 1) if coding else "",
            Unit_Test_Coverage_Pct=COV[s - 1] if COV[s - 1] else "",
            Build_Success_Rate_Pct=round(rng.uniform(80, 88) if crunch else rng.uniform(90, 98), 1) if coding else "",
            Static_Analysis_Critical_Issues=int(rng.integers(6, 15) if crunch else rng.integers(0, 6)) if coding else "",
            Code_Smells=int(loc / 1000 * rng.uniform(5, 9)) if coding else "",
            Tech_Debt_Days=round(loc / 1000 * (0.9 if crunch else 0.6) * rng.uniform(0.9, 1.1), 1) if coding else "",
            Defect_Density_per_KLOC=round(len(b) / (loc / 1000), 2) if loc else "",
            Nightly_Pipeline_Success_Pct=round(rng.uniform(70, 85) if 6 <= s <= 13 else rng.uniform(90, 99), 1) if s >= 5 else "",
            Labelled_Signals_Cumulative=LABELLED.get(s, 4050 if s > 18 else ""),
            Classifier_Macro_F1=F1.get(s, ""), Launch_Model_AUC=AUC.get(s, ""), Briefing_Factual_Accuracy_Pct=BACC.get(s, "")))
    return pd.DataFrame(rows)

CR_T = {
 "Ingestion Connectors":["Retry logic swallows the exception, please log and re-raise","Hard-coded page size, move to config","No unit test for partial date parsing","Connector should be idempotent, add upsert key","Please handle HTTP 429 with backoff"],
 "Entity Resolution":["Fuzzy threshold of 0.8 looks arbitrary, add evaluation evidence","Alias table lookup inside loop, will not scale for backfill","Add test cases for subsidiary roll-up"],
 "Data Quality":["Reconciliation tolerance hard-coded at 2 percent","Rule fails silently when source count is zero","Add lineage write to the backfill path"],
 "Signal Classifier":["Train/test split is not grouped by asset, risk of leakage","Label mapping duplicated in two modules","Log model version with every prediction","Evaluation notebook should move into the harness"],
 "Launch Probability Model":["Feature uses approval date, that is leakage for launch prediction","Only 38 positive events, please use repeated CV and report variance","Magic numbers in rule overrides, document the source","Calibration plot missing from validation pack"],
 "Briefing Generator (GenAI)":["Prompt embeds dates as free text, verify against source before render","No token budget check before the call","Citation IDs are positional, will break when retrieval order changes","Add regression test with the gold-standard briefing set"],
 "Alerting & Workflow":["Approval routing has no fallback approver","Threshold read once at start-up, needs refresh","Audit record written after notification, should be before"],
 "Web UI":["Component re-renders full inbox on every filter change","Role check done only client side","Dates not localised","Missing loading and error states"],
 "API / Backend":["Endpoint lacks pagination","N+1 query on signal detail","Add request validation schema","Timeout should be configurable"],
 "Infra / DevOps":["Secrets referenced in plain text in pipeline file","No rollback step in deploy job","Add alert de-duplication to monitoring rule"],
}
def build_reviews(bugs):
    rows = []; pr = 100
    for s in range(3, N_ACT + 1):
        k = int(rng.integers(5, 9))
        for _ in range(k):
            pr += int(rng.integers(1, 6))
            ph = str(rng.choice(active(s))); mod = str(rng.choice(MODS[ph]))
            auth = [t for t in MOD_OWNER[mod] if on_team(t, s)] or ["NIP-10"]
            a = str(rng.choice(auth))
            revs = [t for t in ("NIP-02","NIP-04","NIP-07","NIP-15","NIP-10","NIP-09","NIP-12") if on_team(t, s) and t != a]
            rows.append([f"PR-{pr}", s, s_start(s) + timedelta(days=int(rng.integers(0, 11))), mod, NAME[a], NAME[str(rng.choice(revs))],
                         str(rng.choice(CR_T[mod])), str(rng.choice(["Blocker","Major","Minor","Nit"], p=[.1,.3,.4,.2])),
                         str(rng.choice(["Resolved","Resolved","Resolved","Accepted as tech debt","Won't fix"], p=[.3,.3,.2,.14,.06]))])
    df = pd.DataFrame(rows, columns=["PR_ID","Sprint","Date","Module","Author","Reviewer","Review_Comment","Comment_Severity","Outcome"])
    df["Date"] = df.Date.apply(lambda d: d if d.weekday() < 5 else d - timedelta(days=d.weekday() - 4))
    return df

# ---------------- budget
NONLAB = [  # category, planned, actual, comment
 ("Cloud infrastructure", 96000, 131500, "12 extra weeks of environments plus larger backfill compute"),
 ("LLM API usage", 40000, 88200, "Citation tracing and verification passes roughly doubled tokens per briefing"),
 ("Licensed data (MedLexa)", 120000, 135000, "Contract signed 5 weeks late, extended term"),
 ("Software tools and licences", 28000, 31400, ""),
 ("External pen test and validation", 35000, 42000, "Re-test after two high findings"),
 ("Travel and workshops", 30000, 38600, "Extra labelling and change management workshops"),
]
CHANGE_REQUESTS = [
 ("CR-01", date(2025,4,24), "Entity resolution service for drug, company and trial aliases", 118000, "Approved", "+3 weeks on ingestion"),
 ("CR-02", date(2025,10,9), "Citation tracing and human-in-the-loop approval for GenAI briefings", 96000, "Approved", "+4 weeks on briefing"),
 ("CR-03", date(2025,10,23), "Hybrid rules plus ML launch scoring and schedule extension to Feb 2026", 150000, "Approved (partly funded, vendor absorbs remainder)", "+12 weeks overall vs baseline"),
]

def build_budget(ts, plan):
    order = ["P1","P2","P3","P4","P5","P6","P7","P8","PM"]
    pl = plan.groupby("Phase_ID").agg(h=("Hours","sum"), c=("Cost_EUR","sum"))
    ac = ts.groupby("Phase_ID").agg(h=("Hours","sum"), c=("Cost_EUR","sum"))
    rows = [["Labour", PH_NAME[p], round(pl.h[p]), round(pl.c[p], 2), round(ac.h[p], 1), round(ac.c[p], 2), ""] for p in order]
    rows += [["Non-labour", c, "", p, "", a, n] for c, p, a, n in NONLAB]
    df = pd.DataFrame(rows, columns=["Cost_Type","Phase_or_Category","Planned_Hours","Planned_Cost_EUR","Actual_Hours","Actual_Cost_EUR","Comment"])
    sub = df.Planned_Cost_EUR.sum()
    cont = round(sub * 0.08, -3)
    df.loc[len(df)] = ["Contingency", "Management contingency (8%)", "", cont, "", 0, "Fully drawn down against overruns by Sep 2025"]
    df["Variance_EUR"] = df.Actual_Cost_EUR - df.Planned_Cost_EUR
    df["Variance_Pct"] = (100 * df.Variance_EUR / df.Planned_Cost_EUR).round(1)
    return df

def build_monthly(ts, plan):
    t = ts.copy(); t["Month"] = pd.to_datetime(t.Week_Start).dt.to_period("M").astype(str)
    p = plan.copy(); p["Month"] = p.w.apply(lambda w: (START + timedelta(days=7 * int(w))).strftime("%Y-%m"))
    m = pd.DataFrame({"Planned_Labour_EUR": p.groupby("Month").Cost_EUR.sum(), "Actual_Labour_EUR": t.groupby("Month").Cost_EUR.sum()}).fillna(0).round(0)
    m["Cumulative_Planned_EUR"] = m.Planned_Labour_EUR.cumsum(); m["Cumulative_Actual_EUR"] = m.Actual_Labour_EUR.cumsum()
    return m.reset_index().rename(columns={"index": "Month"})

def build_all():
    ts = build_timesheet(); plan = build_planned_effort(); st = build_stories(); bugs = build_bugs()
    sm = build_sprint_metrics(st, bugs, ts); rev = build_reviews(bugs); bud = build_budget(ts, plan); mon = build_monthly(ts, plan)
    return dict(ts=ts, plan=plan, stories=st, bugs=bugs, sm=sm, rev=rev, bud=bud, mon=mon)

if __name__ == "__main__":
    d = build_all(); b = d["bud"]
    P, A = b.Planned_Cost_EUR.sum(), b.Actual_Cost_EUR.sum()
    print(b.to_string()); print("planned", P, "actual", A, "overrun %", round(100 * (A - P) / P, 1))
    print("rows ts", len(d["ts"]), "bugs", len(d["bugs"]), "stories", len(d["stories"]), "reviews", len(d["rev"]))
    print(d["sm"][["Sprint","Committed_Points","Completed_Points","Planned_Pct_Complete","Actual_Pct_Complete","Bugs_Raised","Bugs_Closed","Bugs_Open_End_Of_Sprint","LOC_Total","Hours_Logged"]].to_string())
    print(d["bugs"].Status.value_counts(), d["stories"].Status.value_counts())
