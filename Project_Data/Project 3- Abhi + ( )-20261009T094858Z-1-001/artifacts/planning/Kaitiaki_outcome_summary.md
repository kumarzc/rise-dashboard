# Kaitiaki — Interim outcome summary

**As of:** 6 September 2026 (week 13 of 26; Sprint 7)  
**Author:** James MacKenzie  
**Audience:** Steering, and the outcome-prediction corpus this dump belongs to  
**Status:** In flight — not closed. This is an interim call plus forecast, not a completion report.

---

## Headline

**Tracking on budget, not yet tracking on time, quality under strain.** Design (M1) and intake MVP (M2) landed on their dates. Beta (M3, 9 Oct) is Amber: the first live Salesforce write hit the wrong business unit (KAI-71) and the CRM platform owner has frozen further writes through 19 Sep. The statutory job — opt-out across **all 15 BUs** inside 30 days — is not met until that coverage exists. Manual process is still running in parallel; one live case sat at **day 22** this week (Partnerships champion on leave).

---

## On time?

| Milestone | Planned | Actual / forecast | Call |
|-----------|---------|-------------------|------|
| M1 Design | 17 Jul 2026 | 17 Jul 2026 | **On time** |
| M2 MVP Phase 0 | 28 Aug 2026 | 28 Aug 2026 (accepted with defects) | **On time, Amber quality** |
| M3 Beta | 9 Oct 2026 | Forecast at risk — 6/15 BUs if freeze holds | **At risk** |
| M4 Production | 20 Nov 2026 | Forecast holds **if** M3 does not slip more than one sprint | Watch |
| M5 Handover | 4 Dec 2026 | Holds only with no extra sprint | Watch |

Calendar % elapsed: **50%** (13/26 weeks). Story throughput is behind calendar (~29% of JIRA tickets Done) because Phase 2 integrations are a conveyor, not parallelisable past Rajesh.

**Call:** not late yet; **likely delayed on M3 scope** (coverage), not on M3 date. A full two-week slip of M3 would push M4/M5 into a conversation about an extra sprint (~NZD 13k personnel), which would consume remaining contingency.

---

## On budget?

| | NZD |
|--|-----|
| Envelope | 500,000 |
| YTD actual (31 Aug) | 244,800 |
| EAC | 499,200 |
| Variance at completion | **800 under** |

Personnel EAC +12,000 (labelling OT in July, Salesforce firefighting in August/September). Licences EAC +3,200 (n8n Enterprise + extra Graph app + extra Marketing Cloud seat). Offset by infra and travel underspend and NZD 10,000 unused contingency (forecast).

**Call:** **on budget**. No additional-funds request. See [budget_tracker.md](../tracking/budget_tracker.md).

---

## What went well

- Residency decision (DEC-03) and threat model were taken at M1, not bolted on. Requester PII has not left Auckland.
- HITL queue was usable by Privacy Office operators on first demo (Sprint 6 retro). Fiona’s bar is explicit and the team is building to it.
- n8n as fabric (DEC-01) is the right operability bet; skeleton + contract (`DELETED`/`CROSSED`/`NA`) shipped before the long tail of connectors.
- Vault, RBAC, and “engineer cannot Send” (BUG-11) closed before M2. Security stories did not slip behind features.
- Budget discipline: overruns named and drawn from contingency (C-01, C-02), envelope intact.

## What went wrong

- **Wrong-BU suppress (KAI-71 / ISS-04 / ESC-03).** Dry-run as a query flag is not a control (BUG-10 near-miss in Sprint 6; live miss in Sprint 7). BU IDs lived in a canvas default copied from Grant’s notes — the Sprint 6 retro already called this out and we still missed Salesforce.
- **15-system heterogeneity (R-01).** DEC-04 kept all 15 BUs in scope. Partnerships has no API; Adobe times out on 2.1M profiles; freeze blocks the largest list. The statutory bar is the schedule risk.
- **Classifier false positives (KAI-70).** Complaints scored 0.81–0.84 and auto-confirmed. Threshold raised to 0.90. Dual-write created champion tabs before HITL (ISS-08).
- **Phase 3 still exists in the real world.** Day-22 manual case (ISS-11) is the failure mode we are funded to kill; KAI-22 (nudge bot) was not brought forward until Fiona escalated it in Slack.
- **Single-threaded integrations.** Rajesh is the conveyor. Sprint 7 planning over-committed Adobe + Braze + freeze + KAI-71.

## Quality

20 bugs logged; 9 open + 1 in review. Three Critical historically (SLA clock — fixed; dry-run wrote anyway — fixed; wrong BU — open). Coverage on shipped code ~72%. Eval harness once reported recall on the training split (BUG-06, fixed). English-only classifier is an open steering question (ESC-05 / KAI-87).

## Forecast (if nothing else breaks)

- M3 on 9 Oct with **either** nzNews UAT in a 48-hour freeze exception **or** documented 6/15 BU coverage.
- M4 20 Nov still plausible.
- EAC stays inside 500,000.
- Residual: Partnerships on RPA (Sprint 10), te reo coverage, Legal opinion on CROSSED (KAI-83, 11 Sep).

If Grant refuses the window **and** Adobe/Braze slip, treat M3 as failed on coverage even if the date is met — that is a poor outcome for a Privacy Act control, not a Green milestone.
