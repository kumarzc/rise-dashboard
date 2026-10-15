# Project Kaitiaki — Requirements

**Source:** Mini-case *Trident Media Privacy Office* (Abhineet Yadav, APAL 3) plus discovery workshops 9–19 Jun 2026.  
**Owner:** Priya Nair  
**As of:** 6 September 2026  
**Traceability:** JIRA epic keys KAI-1 … KAI-5.

---

## 1. Actors

| Actor | Description |
|-------|-------------|
| Requester | A person exercising the Privacy Act 2020 right to opt out of direct marketing. Identity of record is email **X**. |
| Privacy Office operator | Fiona Walsh’s team. Qualifies edge cases, reviews HITL queue, sends the requester reply. |
| BU privacy champion | One of 15. Exception handler after go-live; UAT owner now. |
| Orchestrator | Agentic workflow that fans X to BU agents and aggregates results. |
| BU agent | n8n (or RPA) worker bound to one system of record. |
| Auditor / OPC | Reads evidence pack; never mutates. |

---

## 2. As-is process (must be preserved as business outcomes)

From the Trident Privacy Office Opt-Out Process:

| Phase | As-is steps | To-be AI adoption |
|-------|-------------|-------------------|
| **0 Qualify request** | Check mailbox; read body and confirm it is a right-to-opt-out; note requester email X; create a new tab for X in shared spreadsheet S | Model to qualify emails; extract X from qualified emails; case service replaces the new tab |
| **1 Fan out to all BUs** | Share X with 15 BU privacy champions via S | Agentic workflow spawns BU agents |
| **2 BU-level subprocess** | Champion searches CRM / CLM / mailing lists; DELETE X or mark DO NOT CONTACT; report DELETED / CROSSED / NA with timestamp; reply-all on the master thread | n8n workflows check, mutate, report back to the orchestrator |
| **3 Iterate across BUs** | Privacy Office chases non-responders on the thread and sheet | **Eliminate** |
| **4 Closure** | Reply to X that opt-out succeeded; close BU thread; archive the case in S | Compile BU action summary + draft email; Privacy Office reviews and sends; case closes |

Statutory constraint (unchanged): **30 days** from receipt to acknowledge, verify, act and respond, with no subsequent direct email from any BU, department, product or corporate function.

---

## 3. Functional requirements

### 3.1 Phase 0 — Qualify and intake (KAI-1)

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| FR-01 | Poll `privacyoffice@trident.co.nz` at least every 5 minutes during 07:00–22:00 NZST, hourly overnight | Must | Done |
| FR-02 | Classify each inbound message as `OPT_OUT`, `OTHER`, or `NEEDS_REVIEW` | Must | Done (KAI-10) |
| FR-03 | Recall on `OPT_OUT` ≥ 0.98 on the held-out 18-month mailbox sample; precision ≥ 0.95 | Must | Amber — see BUG-01 / KAI-70 |
| FR-04 | Extract requester email identity X (From, Reply-To, or in-body). If multiple candidates, route to HITL | Must | Done (KAI-11) |
| FR-05 | Deduplicate if an open case already exists for X | Should | In progress (KAI-19) |
| FR-06 | Create a case with unique ID, received-at (SLA start), raw MIME pointer, model scores | Must | Done (KAI-12) |
| FR-07 | Dual-write a tab to spreadsheet S until M4, so champions are not blind during transition | Must | In progress (KAI-24); defect KAI-72 |
| FR-08 | HITL queue for `NEEDS_REVIEW` and low-confidence OPT_OUT (< 0.80) | Must | Done (KAI-13) |
| FR-09 | Support English and te reo Māori request phrasing | Should | Partial (English only in MVP) |
| FR-10 | Resolve SSO collisions: same natural person, different product emails | Should | To Do (KAI-16) |

### 3.2 Phase 1 — Fan-out (KAI-2)

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| FR-11 | On case confirm, spawn one work item per configured BU agent | Must | In progress (KAI-20) |
| FR-12 | BU agent contract: input `{caseId, X, correlationId}`; output `{status: DELETED\|CROSSED\|NA, system, timestamp, operator}` | Must | Done (KAI-21) |
| FR-13 | Fan-out is idempotent; retries must not double-mutate | Must | In progress (KAI-23) |
| FR-14 | Phase 3 chasing is replaced by SLA timers and auto-nudge to champion + orchestrator retry | Must | To Do (KAI-22) |

### 3.3 Phase 2 — BU mutate (KAI-3)

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| FR-15 | For each BU, search the system of record for X | Must | Partial (nzNews done; 2 in build; 12 remaining) |
| FR-16 | If present and the system supports delete: remove X and return DELETED | Must | Partial |
| FR-17 | If present and delete is not supported: set Do Not Contact / suppression and return CROSSED | Must | Partial |
| FR-18 | If absent: return NA. NA is a successful terminal state, not a failure | Must | Done in skeleton |
| FR-19 | Dry-run mode that searches but does not write (UAT) | Must | Done (KAI-42) |
| FR-20 | Secrets for 15 systems live in the vault; no secrets in n8n canvas | Must | Done (KAI-41) |
| FR-21 | Partnerships / B2B (no API): attended RPA with champion confirmation | Should | To Do (KAI-39) |

### 3.4 Phase 4 — Closure (KAI-4)

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| FR-22 | When all 15 agents are terminal, compile a per-BU summary | Must | To Do (KAI-50) |
| FR-23 | Draft requester confirmation from `privacyoffice@trident.co.nz` for operator review and send | Must | To Do (KAI-51) |
| FR-24 | Close the BU notification thread and archive the case (and the S tab) | Must | To Do (KAI-52) |
| FR-25 | No requester-facing send without Privacy Office operator action (HITL) | Must | Decided DEC-05 |
| FR-26 | Surface SLA clock; escalate internally at day 10, 20, 25 | Must | To Do (KAI-53) |

### 3.5 Console, audit, compliance (KAI-5)

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| FR-27 | Case list with status-by-BU matrix for 15 BUs | Must | In progress (KAI-60) |
| FR-28 | Immutable audit log of every search and mutation | Must | In progress (KAI-61) |
| FR-29 | RBAC: operator, champion, auditor, engineer | Must | Done (KAI-62) |
| FR-30 | Evidence pack export (PDF + JSON) for OPC / Privacy Act | Must | To Do (KAI-63) |
| FR-31 | Console WCAG 2.2 AA | Should | In progress (KAI-64) |

---

## 4. Non-functional requirements

| ID | Category | Requirement | Target |
|----|----------|-------------|--------|
| NFR-01 | Latency | Phase 0 qualify + extract p95 | ≤ 30 s from mailbox arrival |
| NFR-02 | Latency | Full 15-BU happy path p50 | ≤ 4 hours (APIs); ≤ 1 business day including RPA |
| NFR-03 | Availability | Intake + console | 99.5% 07:00–22:00 NZST Mon–Sun |
| NFR-04 | Residency | Requester PII (X, MIME, model prompts, logs) | Auckland region only (DEC-03) |
| NFR-05 | Retention | Raw MIME + audit | 7 years (legal hold aligned with Trident records schedule) |
| NFR-06 | Security | Vault, least privilege, no PII in n8n execution logs at info level | Threat model KAI-81 accepted |
| NFR-07 | Observability | Structured logs, caseId correlation, PagerDuty on poller fail | M3 exit |
| NFR-08 | Volume | Design for 50 cases/day peak (current ~8–12/week; spike to ~40 around product incidents) | Load test Sprint 11 |
| NFR-09 | Accuracy | Missed opt-out (false negative) treated as Sev-1 | Incident process with Fiona |
| NFR-10 | Locale | NZST, dd/MM/yyyy, te reo Māori in requester templates | Luca / Priya |

---

## 5. Explicit non-requirements

- Erasure of the SSO account or on-platform viewing history.
- Opt-out of push, SMS, or in-app messages.
- Automatic send of the requester reply (always HITL).
- Replacement of BU systems of record.

---

## 6. Open requirement questions

| Q | Owner | Due | Notes |
|---|-------|-----|-------|
| Does CROSSED on Salesforce Sales Cloud satisfy “no direct email from any corporate function”? | Catherine Ng | 18 Sep 2026 | KAI-83, ISS-09 |
| Are BigQuery audience lists a “mailing list” under the Act if they only feed ads, not email? | Anaru Te Rangi | 25 Sep 2026 | Affects BU 10 |
| Te reo Māori classifier coverage — MVP exception or M3 gate? | Priya Nair | 11 Sep steering | Currently English-only |
