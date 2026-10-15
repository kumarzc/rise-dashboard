# Project Kaitiaki — RAG status

**As of:** Friday 4 September 2026 (week 13 of 26; Sprint 7)  
**Published by:** James MacKenzie  
**Audience:** Steering (Fiona Walsh, Marcus Reid) and AI CoE leadership  
**Overall: AMBER**

The programme is on calendar for M3 Beta (9 Oct) only if the Salesforce wrong-BU defect (KAI-71) is closed this week and Grant Holloway grants a write window. Scope, legal semantics, and classifier false positives keep the rating off Green. Budget EAC is still inside NZD 500,000.

---

## 1. Overall

| Dimension | RAG | Trend vs last week | One-line |
|-----------|-----|--------------------|----------|
| Overall | **Amber** | → stable Amber (3 weeks) | Beta date at risk; MVP in production-adjacent UAT with known defects |
| Schedule | **Amber** | ↓ from Green (22 Aug) | KAI-71 + CRM freeze consume Sprint 7 buffer |
| Scope | **Amber** | → | 15 BUs confirmed in-scope; 3 of 15 connectors live or in UAT |
| Budget | **Green** | → | EAC NZD 499,200 vs 500,000 envelope |
| Quality / risk | **Amber** | ↓ | False-positive classifier (KAI-70); Highest-severity suppress bug |
| People | **Green** | → | 9.2 FTE in place; Luca at 60% is the only pinch |

---

## 2. By milestone

| Milestone | Date | RAG | Why |
|-----------|------|-----|-----|
| M1 Design complete | 17 Jul 2026 | **Green** | Closed on time. Residency (DEC-03), threat model (KAI-81), labelled set v1. |
| M2 MVP Phase 0 intake | 28 Aug 2026 | **Amber** | Declared done with defects: KAI-70 (complaints classified as opt-out), KAI-72 (duplicate sheet tabs). HITL queue is catching the worst of KAI-70. |
| M3 Beta fan-out + BU agents | 9 Oct 2026 | **Amber** | Orchestrator (KAI-20) and Braze/Adobe (KAI-32/33) in Sprint 7. Salesforce UAT blocked on KAI-71 and freeze (ISS-07 / ESC-03). Path to 8/15 BUs by M3 is tight. |
| M4 Production | 20 Nov 2026 | **Green** | Not started. 6 weeks of buffer after M3 if Beta holds. |
| M5 Handover | 4 Dec 2026 | **Green** | Not started. |

---

## 3. By epic / workstream

| Epic | RAG | % complete (points done / committed) | Commentary |
|------|-----|--------------------------------------|------------|
| KAI-1 Qualification & intake | **Amber** | 31 / 34 pts in epic still growing (KAI-16, KAI-87 added) | Classifier live. Recall target 0.98 not independently sampled this week (KAI-15 in progress). False positives leaking complaints into the case queue. |
| KAI-2 Agentic fan-out | **Amber** | 5 / 21 | Contract done. Orchestrator and idempotency are Sprint 7. Phase 3 elimination (KAI-22) is Sprint 9. |
| KAI-3 BU n8n integrations | **Red** | 24 / 55 | Skeleton, vault, dry-run, nzNews connector coded — then KAI-71. Remaining 12 BUs are a conveyor; freeze stops the first production-like write. |
| KAI-4 Closure & comms | **Green** | 0 / 18 | Intentionally late. Not on the critical path until Sprint 10. |
| KAI-5 Console, audit, compliance | **Amber** | 10 / 29 | RBAC and residency done. Console matrix (KAI-60) and audit log (KAI-61) in Sprint 7; timeout bug KAI-73. |

---

## 4. Weekly trend (simulated Friday snapshots)

| Week ending | Overall | Schedule | Scope | Budget | Quality | Notes |
|-------------|---------|----------|-------|--------|---------|-------|
| 12 Jun (W1) | Green | Green | Green | Green | Green | Kickoff. 15-BU inventory started. |
| 19 Jun | Green | Green | Green | Green | Green | As-is walkthrough with Fiona. |
| 26 Jun | Green | Green | Amber | Green | Green | Partnerships has no API — RPA added to scope (DEC-04 later). |
| 3 Jul | Green | Green | Amber | Green | Green | Labelling behind; Tomasz pulling weekend. |
| 10 Jul | Amber | Amber | Amber | Green | Green | Mailbox extract delayed 4 days. Recovered inside Sprint 3. |
| 17 Jul **M1** | Green | Green | Amber | Green | Green | M1 accepted. 15 BUs confirmed in-scope (DEC-01/04). |
| 24 Jul | Green | Green | Amber | Green | Green | Classifier v1 beats precision gate; recall 0.94 (below 0.98). |
| 31 Jul | Green | Green | Amber | Green | Amber | Recall lifted to 0.97 with guidelines v2 still pending. |
| 7 Aug | Green | Green | Amber | Green | Amber | n8n skeleton up. Vault live. |
| 14 Aug | Green | Green | Amber | Amber | Amber | n8n Enterprise licence + extra Graph app — licences over plan. |
| 21 Aug | Amber | Green | Amber | Amber | Amber | Salesforce sandbox mapping unclear. Grant flags freeze. |
| 28 Aug **M2** | Amber | Green | Amber | Green | Amber | M2 accepted with defects. Contingency NZD 4k drawn. |
| **4 Sep (this week)** | **Amber** | **Amber** | **Amber** | **Green** | **Amber** | KAI-71 in Review. ESC-03 raised 3 Sep. EAC 499.2k. |

Trend reading: the programme has been **Amber overall since 21 Aug**. Quality has not been Green since 24 Jul. Schedule dropped Amber this week for the first time since M1.

---

## 5. This week's moves (1–5 Sep)

- Rajesh Patel isolated KAI-71 to a hardcoded Salesforce Business Unit ID from the commercial org, not nzNews Marketing Cloud. Fix in Review; Helen Croft UAT (KAI-80) paused.
- Priya Nair and Catherine Ng scheduled KAI-83 workshop 11 Sep (after steering).
- Daniel Okonkwo started KAI-15 missed-opt-out sampling on the last 90 days of mailbox (n = 140).
- Luca Moretti walkthrough of console IA with Fiona’s two operators — KAI-64 — 3 Sep.

---

## 6. Asks of steering (11 Sep 2026)

1. **Grant Holloway / Marcus Reid:** a 48-hour Salesforce write window in the week of 14 Sep, or formally slip nzNews UAT to Sprint 8 and accept M3 at 6/15 BUs instead of 8/15.
2. **Catherine Ng:** DELETED vs CROSSED written opinion by 18 Sep (already the JIRA due date).
3. **Fiona Walsh:** confirm English-only classifier is acceptable through M3, with te reo Māori (KAI-87) as Sprint 8 — or make it an M3 gate.

---

## 7. Cross-references

- Defects: [bug_tracker.csv](bug_tracker.csv), JIRA KAI-70 … KAI-73.
- Issues: [issues_log.md](../issues/issues_log.md) ISS-04, ISS-07, ISS-09.
- Escalation: [escalations_log.md](../issues/escalations_log.md) ESC-03.
- Risks: [risk_register.csv](../risks/risk_register.csv) R-01, R-02, R-05.
- Budget: [budget_tracker.md](budget_tracker.md).
