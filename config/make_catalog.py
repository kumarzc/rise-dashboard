"""Writes config/metric_catalog.csv, dimension_weights.csv. Edit the CSVs afterwards (or rerun this)."""
import csv
H = ["metric_id","name","dimension","direction","target","warning","critical","unit","weight","definition","source_artifacts"]
R = [
 # Project
 ("velocity_vs_runrate_pct","Sprint velocity","Project","higher",100,85,70,"% of run-rate",1.0,"Story points completed in the sprint as % of the mean of the previous 3 sprints (first sprint = 100)","PRJ-04, PRJ-02, PRJ-03"),
 ("story_completion_pct","Story completion rate","Project","higher",90,80,70,"%",1.2,"Completed / committed at sprint start (points; stories if points absent)","PRJ-04, PRJ-02"),
 ("scope_change_pct","Scope changes","Project","lower",5,10,15,"% of committed",1.0,"Items/points added or removed after sprint start as % of committed","PRJ-06, PRJ-07, PRJ-03"),
 ("schedule_variance_days","Schedule variance","Project","lower",0,7,14,"days",1.5,"Forecast/actual vs baseline milestone date; earned-schedule estimate where no milestone dates exist","PRJ-01, PRJ-08, MD-07"),
 ("budget_variance_pct","Budget variance","Project","lower",0,5,10,"% of plan",1.2,"(Cumulative actual - planned cost) / planned cost","PRJ-10, PRJ-11"),
 # Development
 ("commit_activity_pct","Code commit frequency","Development","higher",100,75,50,"% of run-rate",0.8,"Commits in the sprint as % of mean of previous 3 sprints, team-size adjusted","DEV-01"),
 ("pr_cycle_time_hrs","Pull request trends","Development","lower",48,96,168,"hours",1.0,"Median hours from PR creation to merge (or review turnaround where only that exists)","DEV-02, DEV-03"),
 ("code_issue_density","Code quality scores","Development","lower",4,8,12,"issues / KLOC",1.0,"Static-analysis findings (bugs + vulnerabilities + smells) per KLOC","DEV-06, DEV-08"),
 ("tech_debt_ratio_pct","Technical debt","Development","lower",1,2,4,"% of effort",1.2,"Open technical-debt remediation hours / cumulative logged development hours (register-based)","DEV-07, DEV-06"),
 # Quality
 ("defect_density_per_100sp","Defect density","Quality","lower",3,5,8,"defects / 100 SP",1.2,"Defects detected in the sprint per 100 completed story points","QLT-03, QLT-01"),
 ("defect_leakage_pct","Defect leakage","Quality","lower",10,20,30,"%",1.5,"Defects found in UAT/Production as % of all defects found to date","QLT-04, QLT-01"),
 ("test_coverage_pct","Test coverage","Quality","higher",80,65,50,"%",1.0,"Unit/line test coverage (latest measurement in the sprint)","QLT-08, QLT-09"),
 ("automation_coverage_pct","Automation coverage","Quality","higher",70,50,35,"%",0.8,"Automated cases / total test cases (regression share where given)","QLT-11, QLT-06"),
 # Resource
 ("team_utilization_pct","Team utilization","Resource","band",90,100,110,"%",1.0,"Logged hours / available hours. Healthy band 85-95%; both overload and under-use score down","RES-04, RES-01"),
 ("attrition_rate_pct","Attrition rate","Resource","lower",12,20,30,"% annualised",1.5,"Exits to date / average headcount, annualised over elapsed project time","RES-09, RES-10"),
 ("skill_gap_index","Skill gaps","Resource","lower",0,1,2,"levels",1.0,"Criticality-weighted average of (required - available) proficiency","RES-08, RES-06"),
 ("resource_availability_pct","Resource availability","Resource","higher",90,80,70,"%",1.0,"Capacity available after leave, holidays and vacancies vs planned","RES-03, RES-02"),
 # Communication
 ("escalation_score","Escalation frequency","Communication","lower",0,2,4,"weighted / sprint",1.2,"Escalations raised in the sprint weighted by level (L1=1, L2=2, L3=3)","COM-01, COM-13"),
 ("complaint_score","Customer complaints","Communication","lower",0,2,4,"weighted / sprint",1.2,"Complaints / low-satisfaction signals in the sprint weighted by severity (Low=1 ... Critical=4)","COM-02, COM-03"),
 ("collaboration_index","Collaboration patterns","Communication","higher",80,65,50,"index 0-100",0.8,"Meeting attendance, chat responsiveness and after-hours load combined","COM-04, COM-06, COM-07"),
]
with open("config/metric_catalog.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(H); w.writerows(R)
with open("config/dimension_weights.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["dimension","weight","description"])
    for r in [("Project",0.30,"Delivery against plan: velocity, completion, scope, schedule, budget"),
              ("Development",0.20,"Engineering activity and code health"),
              ("Quality",0.20,"Defects, leakage and test coverage"),
              ("Resource",0.15,"Utilization, attrition, skills, availability"),
              ("Communication",0.15,"Escalations, complaints, collaboration")]: w.writerow(r)
print("ok")
