# Project Kaitiaki — Artifact index

**Programme:** Trident Media Privacy Office Opt-Out Automation  
**Context source:** `projectA/APAL 3 - Abhineet - Trident Media Privacy Office.pdf` (mini-case, Abhineet Yadav, APAL 3)  
**As of:** 6 September 2026 (Sprint 7 of 13)  
**Overall RAG:** **Amber**

---

## 1. Project overview

Trident Media (New Zealand; name and some details anonymised in the source case) runs nzNews, nzRadio and nzVideo for **3 million** known users on a shared SSO. Marketing opt-in at registration feeds promotional, newsletter and events mail.

The Privacy Act 2020 right to opt out is exercised at `privacyoffice@trident.co.nz`. The Privacy Office has **30 days** to acknowledge, verify, act and respond so that **no** BU, department, product or corporate function continues to email the requester.

The as-is process is five phases on a shared spreadsheet **S**: qualify the mailbox, fan identity **X** to **15 BU privacy champions**, each champion searches CRM / CLM / mailing lists and reports `DELETED` / `CROSSED` / `NA`, Privacy Office chases non-responders, then closes. Cycle time is weeks and regularly brushes the statutory window.

**Project Kaitiaki** is the AI CoE delivery: a qualification model, an agentic fan-out, n8n (and RPA) workers per BU, and a Privacy Office console with human-in-the-loop closure. Phase 3 chasing is designed out.

| Item | Value |
|------|--------|
| Start / finish | Monday 8 June 2026 – Friday 4 December 2026 |
| Duration | 26 weeks, 13 × 2-week sprints |
| Current sprint | Sprint 7 (31 Aug – 11 Sep 2026) |
| Budget | **NZD 500,000** authorised; YTD actual **244,800**; EAC **499,200** |
| Team | 10 named, **9.2 FTE** (AI CoE squad + embedded PO) |
| Business sponsor | Fiona Walsh, Head of Privacy Office |
| IT sponsor / budget owner | Marcus Reid, Head of AI CoE |
| Product Owner / Tech Lead | Priya Nair / Wei Chen |
| JIRA project | `KAI` |
| Stack | React, Node.js, PostgreSQL, n8n Enterprise, in-VPC classifier, AWS ap-southeast-2 (Auckland) |

Milestones: **M1 Design** 17 Jul (Done) · **M2 MVP Phase 0** 28 Aug (Done with defects) · **M3 Beta** 9 Oct (Amber, freeze risk) · **M4 Production** 20 Nov · **M5 Handover** 4 Dec.

---

## 2. Contents

| Artifact | Path |
|----------|------|
| This index | [INDEX.md](INDEX.md) |
| One-pager HTML (copy) | [Kaitiaki_onepager.html](Kaitiaki_onepager.html) · also [`../Kaitiaki_onepager.html`](../Kaitiaki_onepager.html) · **view at** [http://127.0.0.1:8765/projectA/Kaitiaki_onepager.html](http://127.0.0.1:8765/projectA/Kaitiaki_onepager.html) (not `file://`) |
| Parent portfolio HTML | [`../../portfolio_summary.html`](../../portfolio_summary.html) · **view at** [http://127.0.0.1:8765/portfolio_summary.html](http://127.0.0.1:8765/portfolio_summary.html) |
| Project overview | [planning/Kaitiaki_overview.md](planning/Kaitiaki_overview.md) |
| Project plan (planned vs actual dates) | [planning/project_plan.md](planning/project_plan.md) |
| Interim outcome | [planning/Kaitiaki_outcome_summary.md](planning/Kaitiaki_outcome_summary.md) |
| JIRA dump (55 issues) | [tracking/jira_dump.csv](tracking/jira_dump.csv) |
| User stories (36) | [requirements/Kaitiaki_user_stories.csv](requirements/Kaitiaki_user_stories.csv) |
| Functional + NFRs | [requirements/functional_nfr.md](requirements/functional_nfr.md) |
| RAG status (weekly trend) | [tracking/rag_status.md](tracking/rag_status.md) |
| Sprint / status reports | [tracking/Kaitiaki_sprint_reports.md](tracking/Kaitiaki_sprint_reports.md) |
| Bug tracker (20 bugs) | [tracking/bug_tracker.csv](tracking/bug_tracker.csv) |
| Budget tracker (category + phase) | [tracking/budget_tracker.md](tracking/budget_tracker.md) |
| Timesheet (130 person-weeks) | [tracking/Kaitiaki_timesheet.csv](tracking/Kaitiaki_timesheet.csv) |
| Code / quality metrics | [tracking/Kaitiaki_quality_metrics.md](tracking/Kaitiaki_quality_metrics.md) |
| Team roster + 15 champions | [resources/team_roster.md](resources/team_roster.md) |
| Slack conversations (5) | [communications/conversations.md](communications/conversations.md) |
| Email thread (KAI-71 / freeze) | [communications/email_thread.md](communications/email_thread.md) |
| Issues log (15) | [issues/issues_log.md](issues/issues_log.md) |
| Escalations log (5) | [issues/escalations_log.md](issues/escalations_log.md) |
| Risk register (7) | [risks/risk_register.csv](risks/risk_register.csv) |
| Mitigations | [risks/mitigations.md](risks/mitigations.md) |
| Decisions log (8) | [decisions/decisions_log.md](decisions/decisions_log.md) |
| Retro Sprint 1 | [retrospectives/Kaitiaki_retro_s01.md](retrospectives/Kaitiaki_retro_s01.md) |
| Retro Sprint 3 (M1) | [retrospectives/Kaitiaki_retro_s03.md](retrospectives/Kaitiaki_retro_s03.md) |
| Retro Sprint 4 | [retrospectives/Kaitiaki_retro_s04.md](retrospectives/Kaitiaki_retro_s04.md) |
| Retro Sprint 6 (M2) | [retrospectives/Kaitiaki_retro_s06.md](retrospectives/Kaitiaki_retro_s06.md) |
| Sprint 7 planning | [meeting_notes/sprint_planning_s7.md](meeting_notes/sprint_planning_s7.md) |
| Backlog grooming 2 Sep | [meeting_notes/backlog_grooming.md](meeting_notes/backlog_grooming.md) |
| Stand-up digest | [meeting_notes/Kaitiaki_standup_notes.md](meeting_notes/Kaitiaki_standup_notes.md) |
| M2 steering / sponsor call | [meeting_notes/Kaitiaki_steering_2026-08-28.md](meeting_notes/Kaitiaki_steering_2026-08-28.md) |
| System design | [architecture/system_design.md](architecture/system_design.md) |

---

## 3. Key metrics

| Metric | Value | Where |
|--------|-------|-------|
| Overall RAG | Amber (stable 3 weeks; schedule dropped Amber this week) | [rag_status.md](tracking/rag_status.md) |
| Budget envelope / EAC | 500,000 / 499,200 NZD | [budget_tracker.md](tracking/budget_tracker.md) |
| YTD spend (31 Aug) | 244,800 NZD | same |
| Contingency drawn / expected | 4,000 YTD; C-02 6,000 committed; 20,000 EAC draw | same |
| Open JIRA (approx.) | 5 epics; many In Progress / To Do in KAI-2/3/4; M2 stories Done | [jira_dump.csv](tracking/jira_dump.csv) |
| Open bugs | 9 Open + 1 In Review of 20 (3 Critical historically; 1 Critical still open — KAI-71) | [bug_tracker.csv](tracking/bug_tracker.csv) |
| Highest risk score | R-01 = 20 (15-system heterogeneity) | [risk_register.csv](risks/risk_register.csv) |
| Open escalations | ESC-03 (freeze), ESC-05 (te reo gate) | [escalations_log.md](issues/escalations_log.md) |
| Cycle-time target | Median ≤ 5 days; P95 ≤ 10; zero 30-day breaches | [project_plan.md](planning/project_plan.md) §2 |
| Hours logged | 4,818 through week ending 4 Sep (4,434 through 28 Aug) | [Kaitiaki_timesheet.csv](tracking/Kaitiaki_timesheet.csv) |
| LOC / coverage | 23,450 prod + 10,080 test; 72% weighted | [Kaitiaki_quality_metrics.md](tracking/Kaitiaki_quality_metrics.md) |
| Interim outcome | On budget; M3 coverage at risk; quality Amber | [Kaitiaki_outcome_summary.md](planning/Kaitiaki_outcome_summary.md) |
| Artifact files | 32 under `artifacts/` plus project-root onepager | this folder |

---

## 4. Cross-references (the spine of the dump)

Read these as one story:

1. **Wrong-BU suppress (the live incident)**  
   Helen Croft’s UAT write set DNC on a Commercial lead.  
   JIRA [KAI-71](tracking/jira_dump.csv) = [BUG-02](tracking/bug_tracker.csv) = [ISS-04](issues/issues_log.md) → [ESC-03](issues/escalations_log.md) + [ESC-04](issues/escalations_log.md) (Legal: internal-only).  
   Full mail chain: [email_thread.md](communications/email_thread.md).  
   Money: contingency C-02 NZD 6,000 in [budget_tracker.md](tracking/budget_tracker.md).  
   Steering choice 11 Sep: 48-hour write window week of 14 Sep **or** M3 at 6/15 BUs.

2. **Classifier quality vs the Act**  
   [KAI-70](tracking/jira_dump.csv) / [BUG-01](tracking/bug_tracker.csv) / [ISS-05](issues/issues_log.md); threshold 0.80 → 0.90 on 1 Sep ([conversations.md](communications/conversations.md) §2).  
   Risk [R-02](risks/risk_register.csv) mitigated in [mitigations.md](risks/mitigations.md).  
   Sampling [KAI-15](tracking/jira_dump.csv); te reo gap [KAI-87](tracking/jira_dump.csv) / [ESC-05](issues/escalations_log.md).

3. **15 BUs and the statutory bar**  
   As-is fan-out is 15 champions ([team_roster.md](resources/team_roster.md) §3). [DEC-04](decisions/decisions_log.md) refused a 3-product MVP.  
   [R-01](risks/risk_register.csv). Partnerships has no API: [ISS-03](issues/issues_log.md), [KAI-39](tracking/jira_dump.csv), and a live day-22 miss [ISS-11](issues/issues_log.md).

4. **DELETED / CROSSED / NA**  
   Words taken from the mini-case. Locked in [DEC-07](decisions/decisions_log.md) and [architecture/system_design.md](architecture/system_design.md) §3.  
   Legal still unsigned: [KAI-83](tracking/jira_dump.csv), [ISS-09](issues/issues_log.md), [R-06](risks/risk_register.csv), Braze mapping [BUG-14](tracking/bug_tracker.csv).

5. **Phase 3 is eliminated, not automated as-is**  
   [KAI-22](tracking/jira_dump.csv) split 5 Sep ([conversations.md](communications/conversations.md) §5): nudge the **old** thread for BUs not on n8n (Sprint 8), orchestrator timers for onboarded BUs (Sprint 9).

6. **Residency**  
   [DEC-03](decisions/decisions_log.md), [KAI-65](tracking/jira_dump.csv), [R-07](risks/risk_register.csv), [ESC-01](issues/escalations_log.md). No vendor SaaS LLM on mail bodies.

7. **Money**  
   Same 500,000 / 244,800 / 499,200 in the [project plan](planning/project_plan.md) §7 and the [budget tracker](tracking/budget_tracker.md). n8n licence overage is [DEC-08](decisions/decisions_log.md) / [ESC-02](issues/escalations_log.md).

8. **People**  
   Assignees in JIRA and the bug tracker are the [roster](resources/team_roster.md). Champions Helen Croft, Ben Al-Rashid, Mei Lin appear in UAT bugs and Slack. Hours in the [timesheet](tracking/Kaitiaki_timesheet.csv) match allocations (100% / 80% / 60%) plus named overtime.

9. **Retrospectives predicted KAI-71**  
   [s04](retrospectives/Kaitiaki_retro_s04.md) asked for BU IDs in vault. [s06](retrospectives/Kaitiaki_retro_s06.md) restated it after BUG-10. Sprint 7 still shipped a canvas default. That chain is the quality story for the outcome model.

---

## 5. What was taken from the mini-case vs synthesised

**Grounded in the PDF**

- Company, products, 3 million users, SSO, marketing opt-in.
- Privacy Act 2020, 30-day clock, mailbox `privacyoffice@trident.co.nz`.
- Manual process too close to 30 days; worse with volume, leave, sheet access.
- Privacy Office asked AI CoE to automate to a few days.
- Five phases, 15 BUs, spreadsheet S, identity X.
- Statuses DELETED / CROSSED / NA.
- AI options: qualify + extract; agentic fan-out; n8n BU workers; eliminate Phase 3; summary + draft email with Privacy Office validation.

**Synthesised (consistent, not in the PDF)**

- Project name Kaitiaki, dates 8 Jun – 4 Dec 2026, NZD 500,000, named team, JIRA keys, RAG history, specific CRM brands (Salesforce, Braze, Adobe, etc.), the KAI-71 incident, and all narrative artifacts.

**Covered from `synth.pdf` (dump spec)**

| Required type | Where |
|---------------|--------|
| Project overview | [Kaitiaki_overview.md](planning/Kaitiaki_overview.md) |
| Requirements / user stories | [Kaitiaki_user_stories.csv](requirements/Kaitiaki_user_stories.csv) + NFRs |
| Plan / timeline planned vs actual | [project_plan.md](planning/project_plan.md) §4 |
| Effort logs / timesheets | [Kaitiaki_timesheet.csv](tracking/Kaitiaki_timesheet.csv) |
| Budget / cost (category **and** phase) | [budget_tracker.md](tracking/budget_tracker.md) |
| Sprint / status reports | [Kaitiaki_sprint_reports.md](tracking/Kaitiaki_sprint_reports.md) |
| Bug / defect log | [bug_tracker.csv](tracking/bug_tracker.csv) |
| Risk register | [risk_register.csv](risks/risk_register.csv) |
| Code / quality metrics | [Kaitiaki_quality_metrics.md](tracking/Kaitiaki_quality_metrics.md) |
| Meeting notes (stand-ups / client calls) | [standup](meeting_notes/Kaitiaki_standup_notes.md), [steering](meeting_notes/Kaitiaki_steering_2026-08-28.md) |
| Final / interim outcome | [Kaitiaki_outcome_summary.md](planning/Kaitiaki_outcome_summary.md) |
| Retrospectives (skill) | [retrospectives/](retrospectives/) s01, s03, s04, s06 |
| HTML one-pager (skill) | [Kaitiaki_onepager.html](Kaitiaki_onepager.html) |
| Parent portfolio (skill) | [`../../portfolio_summary.html`](../../portfolio_summary.html) |

---

## 6. Suggested reading order

1. [Kaitiaki_onepager.html](Kaitiaki_onepager.html) (or [`../Kaitiaki_onepager.html`](../Kaitiaki_onepager.html))  
2. [planning/Kaitiaki_overview.md](planning/Kaitiaki_overview.md) and [planning/project_plan.md](planning/project_plan.md)  
3. [planning/Kaitiaki_outcome_summary.md](planning/Kaitiaki_outcome_summary.md)  
4. [architecture/system_design.md](architecture/system_design.md)  
5. [tracking/rag_status.md](tracking/rag_status.md) and [communications/email_thread.md](communications/email_thread.md)  
6. Then JIRA, bugs, RAID, timesheet, retros, roster as needed.
