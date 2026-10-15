# Sprint 7 planning — 31 August 2026

**Window:** 31 Aug – 11 Sep 2026  
**Facilitator:** James MacKenzie  
**Present:** Priya Nair, Wei Chen, Sarah O'Connor, Rajesh Patel, Amelia Brooks, Tomasz Kowalski, Hannah Kim, Daniel Okonkwo, Luca Moretti  
**Absent:** —  
**Location:** AI CoE, Auckland + Teams (Tomasz, Daniel)

---

## Agenda

1. M2 wash-up (accepted 28 Aug with defects)
2. Goal for Sprint 7
3. Capacity
4. Committed backlog
5. Risks in the sprint

---

## M2 wash-up

MVP Phase 0 is in UAT: mailbox → qualify → extract X → case + HITL. Dual-write to S is on but already showing duplicate tabs (parked as KAI-72). Fiona accepted M2 on the condition that auto-confirm threshold and dual-write-before-HITL are addressed **this sprint**, not next.

---

## Sprint goal

> Orchestrator can fan a confirmed case to BU workers; nzRadio (Braze) and nzVideo (Adobe) dry-runs green; nzNews live UAT unblocked; console shows the 15-BU matrix for operators.

---

## Capacity (points)

| Person | Days | Notes | Points |
|--------|------|-------|--------|
| Wei Chen | 10 | | 8 |
| Sarah O'Connor | 10 | | 8 |
| Rajesh Patel | 10 | | 8 |
| Amelia Brooks | 10 | | 8 |
| Tomasz Kowalski | 10 | | 8 |
| Hannah Kim | 10 | | 5 |
| Daniel Okonkwo | 8 | 80% | 5 |
| Luca Moretti | 6 | 60% | 5 |
| Priya Nair | — | PO, not a points sink | — |
| **Committed** | | | **~40** (stories) + bugs |

---

## Committed

| Key | Title | Points | Assignee |
|-----|-------|--------|----------|
| KAI-20 | Orchestrator spawns per-BU work items | 8 | Wei Chen |
| KAI-23 | Fan-out idempotency and retry | 5 | Sarah O'Connor |
| KAI-24 | Spreadsheet dual-write (hook after confirm) | 5 | Amelia Brooks |
| KAI-32 | Braze connector | 8 | Rajesh Patel |
| KAI-33 | Adobe Campaign connector | 8 | Rajesh Patel (over-commit; Wei to help) |
| KAI-15 | Missed-opt-out sampling | 5 | Daniel Okonkwo |
| KAI-19 | Deduplicate repeat X | 3 | Sarah O'Connor |
| KAI-60 | Console case list + 15-BU matrix | 8 | Amelia Brooks |
| KAI-61 | Audit log | 8 | Sarah O'Connor (over-commit vs KAI-23) |
| KAI-64 | Console UX / a11y | 5 | Luca Moretti |
| KAI-70 | FP classifier (unplanned at planning; added 1 Sep) | 3 | Tomasz Kowalski |
| KAI-80 | Helen Croft UAT | 3 | Hannah Kim |
| KAI-83 | Legal DELETED vs CROSSED | 5 | Daniel Okonkwo |
| KAI-40 | CRM freeze task | 3 | Rajesh Patel |

Planning note: Rajesh + Sarah are over-committed on paper. James flagged it; team accepted because Adobe was supposed to be dry-run only. After 4 Sep (BUG-19, KAI-71) this looks optimistic — see retro risk below.

---

## Risks called in the room

- Grant’s freeze (ISS-07) — “if it bites we slip Helen UAT, not Braze”.
- Luca 60% — SLA clock on list view might slip to Sprint 8.
- Tomasz: te reo not in this sprint unless steering says so (ESC-05 raised 5 Sep, after this meeting).

---

## Definition of done this sprint (agreed)

A confirmed UAT case appears in the console with at least **mock** results for 15 BUs and **real dry-run** results for nzNews + Braze. Adobe optional. No live Salesforce write without Helen + Grant.

*(This DoD was broken on 1 Sep when live write proceeded. That is the retro item.)*
