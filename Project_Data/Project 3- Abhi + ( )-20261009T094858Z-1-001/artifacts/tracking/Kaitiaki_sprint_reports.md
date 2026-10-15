# Kaitiaki — Sprint / weekly status reports

Narrative log (blockers, % complete, shipped). Traffic lights live in [rag_status.md](rag_status.md).  
**As of:** 6 September 2026. **Overall complete (judgement):** ~45% (calendar 50%; tickets Done 16/55 ≈ 29%; M1+M2 of 5 milestones).

| Sprint | Window | Goal | % complete (then) | RAG | Blockers |
|--------|--------|------|-------------------|-----|----------|
| 1 | 8–19 Jun | As-is process + 15-BU inventory | 8% | Green | — |
| 2 | 22 Jun – 3 Jul | Architecture; mailbox extract | 12% | Green | eDiscovery countersign (ESC-01) |
| 3 | 6–17 Jul | M1 | 22% | Green | Labelling delay recovered |
| 4 | 20–31 Jul | Classifier v1 + vault | 30% | Green | Recall 0.94 then 0.97 |
| 5 | 3–14 Aug | Extract X, case, n8n skeleton | 38% | Green | Licence overage (ESC-02) |
| 6 | 17–28 Aug | M2 MVP | 45% | Amber | BUG-10 dry-run write; freeze warning |
| 7 | 31 Aug – 11 Sep (in flight) | Orchestrator + Braze/Adobe + console | ~48% | Amber | KAI-71, freeze ESC-03, Adobe timeout |

---

### Sprint 1 (ended 19 Jun) — 8%

Shipped: as-is map of Phases 0–4; named 15 champions; mailbox volume (~8–12 cases/week).  
Blockers: none. Fiona confirmed 30-day clock is received-at, not first-read.  
Next: architecture options; labelling plan.

### Sprint 2 (ended 3 Jul) — 12%

Shipped: three fabric options (n8n / Step Functions / custom agent); Graph permission request.  
Blockers: 18-month mailbox extract waiting on Catherine (ESC-01). Tomasz idle on labels.  
Next: M1 gates — residency, threat model, labelled v1.

### Sprint 3 (ended 17 Jul) — 22% — **M1**

Shipped: DEC-01 n8n, DEC-03 Auckland-only, DEC-04 all 15 BUs, KAI-14 Graph poller, KAI-17 labelled set, KAI-65, KAI-81.  
Blockers: extract arrived 4 days late (ISS-01); recovered inside the sprint.  
Next: classifier v1.

### Sprint 4 (ended 31 Jul) — 30%

Shipped: KAI-10 classifier, KAI-18 eval harness, KAI-41 vault. Recall 0.97 (target 0.98).  
Blockers: BUG-06 eval reported training-split recall — caught in review.  
Next: extract X, case record, n8n skeleton.

### Sprint 5 (ended 14 Aug) — 38%

Shipped: KAI-11 extract X, KAI-12 case, KAI-30 n8n skeleton, KAI-62 RBAC, KAI-84 guidelines v2.  
Blockers: n8n Enterprise quote vs licences line (ESC-02, closed 14 Aug). Luca at 16h those two weeks (nzNews redesign).  
Next: HITL, Salesforce connector, dry-run, M2.

### Sprint 6 (ended 28 Aug) — 45% — **M2**

Shipped: KAI-13 HITL, KAI-21 contract, KAI-31 nzNews connector (coded), KAI-42 dry-run. M2 accepted with defects.  
Blockers: BUG-10 dry-run still called update; Grant flagged freeze (ISS-07).  
Retro: [Kaitiaki_retro_s06.md](../retrospectives/Kaitiaki_retro_s06.md).

### Sprint 7 (in flight, 6 Sep) — ~48%

Shipped so far: KAI-71 isolated (wrong Commercial BU ID); audit log NA system name (BUG-13); threshold 0.90; dual-write hook moving to CaseConfirmed.  
Blockers: **KAI-71** in Review; Grant freeze through 19 Sep (ESC-03); Adobe timeout (BUG-19); Helen UAT paused (KAI-80).  
Next week: assertion PR, steering 11 Sep (window vs 6/15 BUs), Braze CROSSED mapping (BUG-14).
