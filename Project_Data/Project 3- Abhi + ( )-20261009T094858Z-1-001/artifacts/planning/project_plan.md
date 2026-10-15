# Project Kaitiaki — Project Plan

**Programme:** Trident Media — Privacy Office Opt-Out Automation  
**Sponsor (business):** Fiona Walsh, Head of Privacy Office  
**Sponsor (IT):** Marcus Reid, Head of AI Centre of Excellence  
**Product Owner:** Priya Nair  
**Tech Lead:** Wei Chen  
**Document owner:** James MacKenzie  
**Version:** 1.4  
**Status:** Active — Sprint 7 of 13  
**As of:** 6 September 2026  

---

## 1. Executive summary

Trident Media is a New Zealand media group whose products — **nzNews**, **nzRadio** and **nzVideo** — share a single sign-on identity layer across **3 million** known users. Marketing opt-in is captured at registration and used to send promotional, newsletter and events mail.

Under the **Privacy Act 2020**, individuals have a right to opt out of that direct marketing. Requests arrive at `privacyoffice@trident.co.nz`. The Privacy Office has **30 days** to acknowledge, verify, act and respond, and to ensure no business unit (BU), product or corporate function continues to email the requester.

Today the process is a five-phase manual chain: qualify the mailbox, fan the requester identity **X** out to **15 BU privacy champions** via a shared spreadsheet **S**, wait while each champion searches CRM / CLM / mailing-list systems, chase non-responders, then close the thread. Cycle time is measured in weeks and regularly brushes the 30-day statutory window. The process degrades further when volume spikes, champions are on leave, or the shared sheet has access problems.

**Project Kaitiaki** is the AI CoE response. The target state is an agentic workflow that qualifies inbound mail, extracts X, spawns per-BU agents (n8n workflows against each system of record), mutates lists (DELETED / CROSSED / NA), and drafts the closure pack for Privacy Office review — compressing cycle time from weeks to **a few days**, removing Phase 3 chasing, and cutting legal exposure.

The project is **26 weeks**, **NZD 500,000**, 8 June 2026 – 4 December 2026. At the 6 September 2026 snapshot the programme is **Amber**: Design and MVP (Phase 0 intake) are done; Beta (fan-out + BU integrations) is in flight and blocked on two of the 15 systems; a Highest-severity suppress-to-wrong-BU defect is in review.

---

## 2. Objectives and success criteria

| # | Objective | Success criterion |
|---|-----------|-------------------|
| O1 | Compress opt-out cycle time | Median case closed in **≤ 5 calendar days**; P95 **≤ 10 days**; zero cases breach 30 days |
| O2 | Qualify inbound mail with a model | Precision ≥ 0.95 and recall ≥ 0.98 on held-out Privacy Office mailbox sample (legal bias: prefer false positives over missed opt-outs) |
| O3 | Cover all 15 BUs | Every BU returns DELETED, CROSSED or NA with timestamp; no champion spreadsheet edit required in steady state |
| O4 | Keep a human in the loop at closure | Privacy Office reviews and sends the requester reply; no fully autonomous legal communication |
| O5 | Auditability | Every mutation of X is attributable (who/what/when/system) and exportable for the Office of the Privacy Commissioner |
| O6 | Data residency | Requester PII never leaves the Auckland region |

---

## 3. Scope

### 3.1 In scope

- Inbound mailbox monitoring of `privacyoffice@trident.co.nz` (Microsoft 365).
- Model-based qualification of “right to opt-out” requests and extraction of requester email identity **X**.
- Case record creation (replacing, then dual-writing, spreadsheet S during transition).
- Agentic orchestrator that fans X out to 15 BU agents.
- n8n (and, where no API exists, attended RPA) workflows to search and mutate:
  - outreach / CRM / CLM / mailing-list systems of record;
  - reporting status DELETED (removed), CROSSED (suppressed / Do Not Contact), or NA (not present).
- Privacy Office console: case list, per-BU matrix, SLA clock, audit log.
- Draft requester confirmation and BU close-out email, for Privacy Office review and send.
- Evidence pack export for Privacy Act / OPC enquiries.
- Hypercare and handover to Privacy Office + AI CoE run team.

### 3.2 Out of scope

- Full GDPR / EU data-subject access request (DSAR) portal (Trident’s NZ audience; Privacy Act 2020 is the governing statute). The Phase 0 diagram uses a GDPR icon as a visual shorthand only.
- Account deletion / “right to erasure” across product databases (this programme is **marketing opt-out**, not identity wipe).
- Changes to the SSO registration or marketing opt-**in** capture flow.
- Rebuild of BU CRMs (Salesforce, Braze, Adobe Campaign, Zendesk, Mailchimp, etc.).
- Non-email channels (SMS, push, on-platform messaging) — logged as a follow-on epic, not funded.
- Translation of requester mail (English and te reo Māori are in scope for qualification; other languages defer to Privacy Office).

---

## 4. Timeline and milestones

**Start:** Monday 8 June 2026  
**Finish:** Friday 4 December 2026  
**Cadence:** 13 × 2-week sprints. Current: **Sprint 7** (31 Aug – 11 Sep 2026).

| ID | Milestone | Planned | Actual / forecast | Slip | Status | Exit criteria |
|----|-----------|---------|-------------------|------|--------|---------------|
| M1 | Design complete | 17 Jul 2026 (end Sprint 3) | 17 Jul 2026 | 0 d | **Done** | Architecture signed, threat model, data-residency decision, labelled training set v1 |
| M2 | MVP — Phase 0 intake | 28 Aug 2026 (end Sprint 6) | 28 Aug 2026 (defects open) | 0 d | **Done (with defects)** | Mailbox → qualify → extract X → case + HITL queue live in UAT; dual-write to spreadsheet S |
| M3 | Beta — fan-out + BU agents | 9 Oct 2026 (end Sprint 9) | Forecast 9 Oct **or** 6/15 BUs if freeze holds | 0–14 d risk | **In progress** | Orchestrator + n8n live for nzNews, nzRadio, nzVideo and ≥ 8 of 15 BUs in UAT |
| M4 | Production go-live | 20 Nov 2026 (end Sprint 12) | Forecast 20 Nov (holds if M3 ≤ 1 sprint slip) | — | Not started | All 15 BUs, console, closure pack, 30-day SLA clock; Privacy Office hypercare started |
| M5 | Handover | 4 Dec 2026 (end Sprint 13) | Forecast 4 Dec | — | Not started | Runbooks, residual defects ≤ Minor, budget close, steering sign-off |

```mermaid
gantt
    title Project Kaitiaki — 8 Jun 2026 to 4 Dec 2026
    dateFormat  YYYY-MM-DD
    axisFormat  %b %d
    section Governance
    M1 Design complete           :milestone, m1, 2026-07-17, 0d
    M2 MVP Phase 0               :milestone, m2, 2026-08-28, 0d
    M3 Beta fan-out              :milestone, m3, 2026-10-09, 0d
    M4 Production                :milestone, m4, 2026-11-20, 0d
    M5 Handover                  :milestone, m5, 2026-12-04, 0d
    section Epics
    E1 Email qualification & intake     :e1, 2026-06-08, 2026-09-25
    E2 Agentic fan-out                  :e2, 2026-07-20, 2026-10-09
    E3 BU n8n integrations              :e3, 2026-07-06, 2026-10-23
    E4 Closure & requester comms        :e4, 2026-10-12, 2026-11-20
    E5 Console, audit, compliance       :e5, 2026-06-22, 2026-11-06
```

Sprint calendar:

| Sprint | Window | Focus |
|--------|--------|--------|
| 1 | 8–19 Jun | Discovery, as-is process, BU system inventory |
| 2 | 22 Jun – 3 Jul | Architecture, mailbox access, labelling kickoff |
| 3 | 6–17 Jul | M1: residency, threat model, Graph connector, labelled set |
| 4 | 20–31 Jul | Classifier v1, vault, eval harness |
| 5 | 3–14 Aug | Extract X, case record, RBAC, n8n skeleton |
| 6 | 17–28 Aug | M2: HITL queue, Salesforce nzNews, dry-run UAT |
| **7 (current)** | **31 Aug – 11 Sep** | Orchestrator, Braze, Adobe Campaign, console, defect KAI-71 |
| 8 | 14–25 Sep | Remaining marketing/events lists, SLA clock, identity collisions |
| 9 | 28 Sep – 9 Oct | M3 Beta: advertising CRM, Zendesk, auto-nudge |
| 10 | 12–23 Oct | Mailchimp regional, RPA fallback, closure summary |
| 11 | 26 Oct – 6 Nov | Requester draft email, evidence pack, archive |
| 12 | 9–20 Nov | M4 Production, hypercare runbook |
| 13 | 23 Nov – 4 Dec | M5 Handover, residual defects, steering close |

---

## 5. Deliverables and dependencies

| Deliverable | Owner | Depends on |
|-------------|-------|------------|
| Qualification model + eval harness | Tomasz Kowalski | 18-month mailbox extract (IT / M365); labelling guidelines (Priya / Fiona) |
| Case service and spreadsheet dual-write | Sarah O'Connor | Graph connector; existing sheet S schema (Privacy Office) |
| Orchestrator agent and BU contract | Wei Chen | Case service; vault |
| n8n workflows × 15 BUs | Rajesh Patel | Per-BU credentials (champions); CRM freeze windows (Grant Holloway) |
| Privacy Office console | Amelia Brooks / Luca Moretti | Case service; audit log |
| Closure pack (summary + draft email) | Amelia Brooks / Luca Moretti | Orchestrator completion event |
| Evidence pack exporter | Daniel Okonkwo | Audit log schema (signed by Catherine Ng / Anaru Te Rangi) |
| Hypercare runbook | James MacKenzie | Production cutover checklist |

External dependencies:

1. Microsoft 365 application permission for the privacy mailbox (granted Sprint 3).
2. Salesforce change-freeze for nzNews Commercial (Grant Holloway) — currently a live conflict; see [issues_log.md](../issues/issues_log.md) ISS-07 and [escalations_log.md](../issues/escalations_log.md) ESC-03.
3. Legal sign-off on DELETED vs CROSSED semantics (Catherine Ng) — open, KAI-83.
4. 15 BU champion UAT slots — Helen Croft (nzNews) in Sprint 7; others scheduled Sprint 8–10.

---

## 6. Resource allocation

| Person | Role | Allocation | Primary workstreams |
|--------|------|------------|---------------------|
| Priya Nair | Product Owner | 100% | Backlog, Privacy Office liaison, labelling guidelines |
| James MacKenzie | Scrum Master | 80% | Cadence, RAID, steering pack |
| Wei Chen | Tech Lead / AI Engineer | 100% | Orchestrator, residency, threat model, RPA fallback |
| Sarah O'Connor | Backend Engineer | 100% | Case service, Graph, vault, audit log, dual-write |
| Rajesh Patel | Integration Engineer | 100% | n8n, Salesforce, Braze, Adobe, remaining BUs |
| Amelia Brooks | Full-stack Engineer | 100% | Console, HITL queue, closure pack |
| Tomasz Kowalski | ML Engineer | 100% | Classifier, extract-X, eval, identity collisions |
| Hannah Kim | QA Engineer | 100% | UAT, dry-run, regression, champion sessions |
| Daniel Okonkwo | QA / Privacy Compliance | 80% | Sampling, evidence pack, legal review support |
| Luca Moretti | UX Designer | 60% | Console UX, requester email templates, accessibility |

Stakeholder time (not on project budget as FTE, but required):

- Fiona Walsh, Anaru Te Rangi — 0.5 day / week review.
- BU champions — 2–4 hours per BU during connector UAT.
- Catherine Ng — legal reviews at M1, M3, M4.

---

## 7. Budget (summary)

Total authorised: **NZD 500,000**.

| Category | Plan | YTD actual (to 31 Aug 2026) | EAC |
|----------|------|-----------------------------|-----|
| Personnel | 380,000 | 198,400 | 392,000 |
| Infrastructure | 45,000 | 18,200 | 42,500 |
| Software licences | 35,000 | 21,800 | 38,200 |
| Travel | 10,000 | 2,400 | 6,500 |
| Contingency | 30,000 | 4,000 drawn | 20,000 remaining (10,000 drawn) |
| **Total** | **500,000** | **244,800** | **499,200** |

Personnel is tracking **over** plan because of extra Salesforce firefighting and labelling volume. Licences are **over** (n8n Enterprise plus an additional Graph mailbox app). Travel and infrastructure are **under**. Contingency of NZD 10,000 has been drawn for the Salesforce wrong-BU hotfix capacity. EAC remains inside the NZD 500,000 envelope. Detail: [budget_tracker.md](../tracking/budget_tracker.md).

---

## 8. RAID snapshot

| Type | Count open | Highest item |
|------|------------|--------------|
| Risks | 7 (4 Active, 3 Monitoring) | R-02 classifier miss → statutory breach; R-01 15-system heterogeneity |
| Issues | 12 open of 15 logged | ISS-04 Salesforce suppress writes to wrong BU (KAI-71) |
| Escalations | 2 open of 5 | ESC-03 CRM change-freeze vs Beta date |
| Decisions | 8 logged | DEC-03 Auckland-only processing; DEC-05 HITL at closure; DEC-07 n8n as integration fabric |

Full registers: [risk_register.csv](../risks/risk_register.csv), [mitigations.md](../risks/mitigations.md), [issues_log.md](../issues/issues_log.md), [decisions_log.md](../decisions/decisions_log.md).

---

## 9. Governance

- **Daily standup** 09:15 NZST, #kaitiaki-dev.
- **Sprint events** as per Scrum; current Sprint 7.
- **Steering** fortnightly: Fiona Walsh, Marcus Reid, Priya Nair, Wei Chen, James MacKenzie. Next: 11 Sep 2026.
- **RAG** published weekly to steering. Current overall: **Amber**. See [rag_status.md](../tracking/rag_status.md).

---

## 10. Document control

| Version | Date | Author | Notes |
|---------|------|--------|-------|
| 0.9 | 12 Jun 2026 | Priya Nair | Discovery draft from as-is process |
| 1.0 | 17 Jul 2026 | James MacKenzie | M1 baseline |
| 1.2 | 28 Aug 2026 | James MacKenzie | Post-MVP, known defects |
| 1.4 | 4 Sep 2026 | James MacKenzie | Sprint 7, Salesforce freeze, EAC refresh |
