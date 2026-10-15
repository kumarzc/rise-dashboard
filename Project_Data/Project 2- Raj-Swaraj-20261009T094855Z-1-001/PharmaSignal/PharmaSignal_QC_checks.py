import pandas as pd, glob, re, sys
from datetime import date
sys.path.insert(0,'.'); import ps_core as c
O='/mnt/user-data/outputs/PharmaSignal/PharmaSignal_'
ts=pd.read_csv(O+'Timesheet.csv',parse_dates=['Week_Start']); bugs=pd.read_csv(O+'BugLog.csv',parse_dates=['Date_Raised','Date_Fixed'])
sm=pd.read_csv(O+'Sprint_Metrics.csv',parse_dates=['Sprint_Start','Sprint_End']); st=pd.read_excel(O+'Requirements_UserStories.xlsx')
bud=pd.read_excel(O+'Budget_CostSheet.xlsx'); rk=pd.read_excel(O+'Risk_Register.xlsx'); rev=pd.read_excel(O+'Code_Quality_Metrics.xlsx',sheet_name='Code_Review_Comments')
ms=pd.read_excel(O+'Project_Plan_Timeline.xlsx',sheet_name='Milestones'); summ=pd.read_excel(O+'Budget_CostSheet.xlsx',sheet_name='Summary')
names={t[1] for t in c.TEAM}; ok=True
def chk(n,cond,info=''):
    global ok; ok&=bool(cond); print(('PASS' if cond else 'FAIL'),n,info)
lab=bud[bud.Cost_Type=='Labour']
chk('timesheet cost == budget labour actual', abs(ts.Cost_EUR.sum()-lab.Actual_Cost_EUR.sum())<0.01, f"{ts.Cost_EUR.sum():.2f}")
chk('timesheet hours == budget labour hours', abs(ts.Hours.sum()-lab.Actual_Hours.sum())<1, ts.Hours.sum())
chk('timesheet cost = hours x rate', (ts.Cost_EUR==ts.Hours*ts.Rate_EUR_per_Hour).all())
chk('timesheet dates within project', ts.Week_Start.min().date()==c.START and ts.Week_Start.max().date()<=c.ACT_END)
chk('all week starts are Mondays', (ts.Week_Start.dt.weekday==0).all())
wk=ts.groupby(['Employee_ID','Week_Start']).Hours.sum(); chk('weekly hours per person 4..52', wk.between(4,52).all(), f"max {wk.max()} mean {wk.mean():.1f}")
on=all(c.on_team(r.Employee_ID,r.Sprint) for r in ts[['Employee_ID','Sprint']].drop_duplicates().itertuples()); chk('nobody logs time outside their tenure', on)
chk('sprint hours match timesheet', (sm.Hours_Logged.values==ts.groupby('Sprint').Hours.sum().values).all())
chk('bug count', len(bugs)==sum(c.BUGS_PER_SPRINT)==sm.Bugs_Raised.sum(), len(bugs))
chk('bug ids unique', bugs.Bug_ID.is_unique)
f=bugs.dropna(subset=['Date_Fixed']); chk('fixed >= raised', (f.Date_Fixed>=f.Date_Raised).all())
chk('no bug fixed after project end', f.Date_Fixed.max().date()<=c.ACT_END, f.Date_Fixed.max().date())
chk('closed bugs have fix date; open/deferred do not', bugs[bugs.Status=='Closed'].Date_Fixed.notna().all() and bugs[bugs.Status!='Closed'].Date_Fixed.isna().all())
chk('no open critical/high at closure', not bugs[(bugs.Status!='Closed')].Severity.isin(['Critical','High']).any())
chk('bug raised date inside its sprint', all(c.s_start(r.Sprint_Raised)<=r.Date_Raised.date()<=c.s_end(r.Sprint_Raised) for r in bugs.itertuples()))
chk('assignees are team members on project at the time', all(r.Assigned_To in names for r in bugs.itertuples()))
nm={t[1]:t[0] for t in c.TEAM}
chk('assignee tenure', all(c.on_team(nm[r.Assigned_To],r.Sprint_Raised) for r in bugs.itertuples()))
chk('reviewer/author tenure', all(c.on_team(nm[r.Author],r.Sprint) and c.on_team(nm[r.Reviewer],r.Sprint) and r.Author!=r.Reviewer for r in rev.itertuples()))
chk('sum bugs closed per sprint == closed with dates', sm.Bugs_Closed.sum()==len(f), f"{sm.Bugs_Closed.sum()} vs {len(f)}")
done=st[st.Status=='Done']
chk('completed points per sprint match stories', (sm.Completed_Points.values==[done[done.Actual_Sprint==s].Story_Points.sum() for s in sm.Sprint]).all())
chk('actual pct ends at 100, monotonic', sm.Actual_Pct_Complete.iloc[-1]==100 and sm.Actual_Pct_Complete.is_monotonic_increasing)
chk('risk owners are known people', all(o in names or o in {x[0].replace('Dr. ','') for x in c.CLIENT_TEAM} for o in rk.Owner), set(rk.Owner)-names)
chk('milestone slips non-negative', (ms.Slip_Days>=0).all(), ms.Slip_Days.tolist())
tot=bud[bud.Cost_Type=='Total'].iloc[0]; chk('overrun 20-25%', 20<=tot.Variance_Pct<=25, tot.Variance_Pct)
print(summ.to_string())
print('open backlog by sprint', sm.Bugs_Open_End_Of_Sprint.tolist())
print('S24 pct', sm.Actual_Pct_Complete[23], 'labelled story planned sprint', st[st.User_Story.str.contains('Labelled training')].Planned_Sprint.values, 'peak hc', sm.Team_Headcount.max())
print('PR review S12', sm.Avg_PR_Review_Hours[11], 'pipeline S6', sm.Nightly_Pipeline_Success_Pct[5])
# real-name scan
import zipfile
txt=open(O+'Meeting_Notes.txt').read()+open(O+'README_Backstory.txt').read()
for fn in glob.glob(O+'*.docx'):
    txt+=zipfile.ZipFile(fn).read('word/document.xml').decode()
for w in ['Evalueserve','Johnson','AstraZeneca','Merck','Sanofi','Bayer','Pfizer','Novartis','Roche','Boehringer']:
    chk('no real company: '+w, w not in txt)
print('ALL PASS' if ok else 'SOME FAIL')

print('points', sm.Completed_Points.tolist())
print(st[st.User_Story.str.contains('Labelled')][['Planned_Sprint','Actual_Sprint']].values, sm.Labelled_Signals_Cumulative.tolist()[9:20])
