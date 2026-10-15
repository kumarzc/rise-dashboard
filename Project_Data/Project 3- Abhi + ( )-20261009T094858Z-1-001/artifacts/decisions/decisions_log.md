# Project Kaitiaki — Decisions log

**Owner:** Priya Nair (product) / Wei Chen (architecture)  
**As of:** 6 September 2026

| ID | Date | Decider | Topic | Outcome |
|----|------|---------|-------|---------|
| DEC-01 | 16 Jul 2026 | Marcus Reid | Integration fabric | n8n Enterprise, self-hosted Auckland |
| DEC-02 | 10 Jul 2026 | Priya Nair / Tomasz Kowalski | Qualification approach | Supervised classifier + HITL, not rules |
| DEC-03 | 17 Jul 2026 | Catherine Ng / Wei Chen | Data residency | Auckland region only; in-VPC model |
| DEC-04 | 17 Jul 2026 | Fiona Walsh | Scope of BUs | All 15, including Partnerships via RPA |
| DEC-05 | 24 Jul 2026 | Fiona Walsh | Closure send | Always HITL; never auto-send to requester |
| DEC-06 | 7 Aug 2026 | Priya Nair | Spreadsheet S | Dual-write until M4, then archive export |
| DEC-07 | 28 Aug 2026 | Wei Chen | Agent contract | Canonical DELETED / CROSSED / NA |
| DEC-08 | 14 Aug 2026 | Marcus Reid | Licences overage | n8n Enterprise + extra Graph app approved |

---

## DEC-01 — n8n as integration fabric

**Date:** 16 July 2026  
**Decider:** Marcus Reid (IT sponsor), on recommendation from Wei Chen and Rajesh Patel  
**Options considered:** (a) n8n Enterprise self-hosted in Auckland; (b) AWS Step Functions + Lambdas; (c) custom agent runtime Wei had prototyped.  
**Rationale:** 15 BUs will change. Champions must be able to *see* a failed worker. (c) is not a statutory-clock platform. (b) makes every new BU a PR and Rajesh a bottleneck. n8n stays in-VPC, git-backed, and operable.  
**Outcome:** n8n Enterprise. Wei owns the agent contract so canvases do not snowflake. Thread: [conversations.md](../communications/conversations.md) §3. Licence overage later: DEC-08.

---

## DEC-02 — Model + HITL, not a rule engine

**Date:** 10 July 2026  
**Decider:** Priya Nair, with Tomasz Kowalski  
**Options considered:** (a) keyword / mailbox-rule qualification; (b) supervised classifier with HITL below a confidence gate; (c) general-purpose LLM prompt only.  
**Rationale:** The mailbox mixes opt-outs, complaints, DSARs, journalist queries and junk. Rules will miss te reo and paraphrases (R-02). A naked LLM fails DEC-03 unless it is in-VPC, and even then needs a measured recall.  
**Outcome:** In-VPC classifier + extract, HITL for `NEEDS_REVIEW` and low confidence. Threshold later raised 0.80 → 0.90 (ISS-05) without changing the decision.

---

## DEC-03 — Auckland-only processing

**Date:** 17 July 2026 (M1)  
**Decider:** Catherine Ng (accountable), Wei Chen (responsible)  
**Options considered:** (a) vendor SaaS LLM with NZ processing addendum; (b) in-VPC model on AI CoE GPU in ap-southeast-2; (c) on-prem GPU in the Auckland newsroom.  
**Rationale:** Requester PII in mail bodies is not a demo dataset. (a) failed Legal. (c) has no ops. ESC-01 already required the labelling extract to stay in Auckland.  
**Outcome:** All MIME, X, prompts, completions and traces in Auckland. Remote engineers access via SSO; no replica in Wellington or Christchurch. JIRA KAI-65 Done.

---

## DEC-04 — All 15 BUs in scope, including no-API Partnerships

**Date:** 17 July 2026 (M1)  
**Decider:** Fiona Walsh  
**Options considered:** (a) three products only (nzNews, nzRadio, nzVideo); (b) all 15 BUs named in the as-is fan-out; (c) products plus any BU that already has an API.  
**Rationale:** The Act and the Privacy Office mailbox commitment are “any BU, department, product or corporate function”. Shipping three products would leave the statutory bar unmet and leave Phase 3 chasing alive.  
**Outcome:** 15 BUs in scope. Partnerships (David Okoye) via attended RPA (KAI-39). This is the principal schedule risk (R-01).

---

## DEC-05 — Human in the loop at closure

**Date:** 24 July 2026  
**Decider:** Fiona Walsh  
**Options considered:** (a) auto-send requester confirmation when all 15 BUs terminal; (b) draft + Privacy Office operator send; (c) champion-level send.  
**Rationale:** Requester-facing legal communication from `privacyoffice@trident.co.nz` is a Privacy Office function. Auto-send fails the “acknowledge and respond” duty if the summary is wrong. BUG-11 later showed an engineer role could Send — patched.  
**Outcome:** FR-25. Console Send is operator-only. Draft copy owned by Luca Moretti (KAI-51).

---

## DEC-06 — Spreadsheet dual-write during transition

**Date:** 7 August 2026  
**Decider:** Priya Nair  
**Options considered:** (a) hard cut from S to console at M2; (b) dual-write until M4; (c) keep S as system of record forever.  
**Rationale:** Champions still live in S. A hard cut at M2 would blind 12 BUs. Keeping S forever defeats Phase 3 elimination.  
**Outcome:** Dual-write until M4; then S is a nightly archive. Currently painful (KAI-72, ISS-08) but the decision stands; we are fixing the hook, not reversing it.

---

## DEC-07 — Canonical status vocabulary

**Date:** 28 August 2026 (M2)  
**Decider:** Wei Chen, confirmed with Anaru Te Rangi  
**Options considered:** (a) invent machine statuses (`REMOVED`, `SUPPRESSED`, `ABSENT`); (b) keep as-is words `DELETED` / `CROSSED` / `NA`.  
**Rationale:** Champions, Legal and the spreadsheet already speak (b). Mapping errors (BUG-14 Braze) are cheaper to catch when the word is the business word.  
**Outcome:** Contract KAI-21. Legal still must say whether CROSSED is sufficient on Sales Cloud (KAI-83) — that is semantics of the **action**, not of the **word**.

---

## DEC-08 — Licence overage

**Date:** 14 August 2026  
**Decider:** Marcus Reid  
**Options considered:** (a) stay on n8n community (violates support + SSO needs); (b) approve Enterprise + extra Graph app inside CoE umbrella; (c) revert DEC-01 to Step Functions.  
**Rationale:** Reverting DEC-01 in week 10 is more expensive than NZD 3,200.  
**Outcome:** Licences EAC 38,200. Escalation ESC-02 closed. Budget remains inside 500,000.
