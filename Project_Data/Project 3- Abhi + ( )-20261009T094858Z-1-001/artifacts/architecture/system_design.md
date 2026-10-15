# Project Kaitiaki — System design

**Tech lead:** Wei Chen  
**Last updated:** 3 September 2026 (Sprint 7)  
**Related decisions:** DEC-01 (n8n), DEC-02 (HITL classifier), DEC-03 (Auckland residency), DEC-05 (HITL closure), DEC-06 (spreadsheet dual-write).

---

## 1. Context

Trident products (nzNews, nzRadio, nzVideo) share SSO. Marketing opt-in lives in 15 BU systems of record. Opt-out requests arrive as unstructured email. The architecture replaces the spreadsheet-and-chase operating model with an **intake model + orchestrator + per-BU workers**, without rewriting the CRMs.

```mermaid
flowchart LR
  requester["Requester"] -->|"opt-out email"| mbox["privacyoffice@trident.co.nz<br/>M365"]
  mbox --> poller["Graph poller<br/>Sarah"]
  poller --> qualify["Qualification model<br/>Tomasz"]
  qualify -->|"OPT_OUT / NEEDS_REVIEW"| cases["Case service<br/>Auckland VPC"]
  qualify -->|"OTHER"| archive["Mailbox archive"]
  cases --> hitl["HITL queue<br/>Privacy Office console"]
  hitl --> orch["Orchestrator agent<br/>Wei"]
  orch --> n8n["n8n workers × 15 BUs<br/>Rajesh"]
  n8n --> crm["CRM / CLM / lists"]
  n8n -->|"DELETED / CROSSED / NA"| orch
  orch --> summary["Closure pack"]
  summary --> po["Privacy Office reviews & sends"]
  po --> requester
  cases --> sheet["Spreadsheet S dual-write<br/>until M4"]
```

---

## 2. Logical components

| Component | Responsibility | Runtime | Owner |
|-----------|----------------|---------|-------|
| Graph poller | Incremental mailbox sync, MIME store | ECS Fargate, Auckland `ap-southeast-2` equivalent (Trident AWS ap-southeast-2) | Sarah O'Connor |
| Qualification model | OPT_OUT / OTHER / NEEDS_REVIEW + extract X | In-VPC LLM endpoint (no data leaves Auckland). Fine-tuned classifier + constrained extract | Tomasz Kowalski |
| Case service | Case CRUD, SLA clock, dual-write to S | Node.js, PostgreSQL | Sarah O'Connor |
| HITL / console | Operator queue, 15-BU matrix, send-approval | React, Trident SSO | Amelia Brooks, Luca Moretti |
| Orchestrator | Fan-out, retries, idempotency keys, completion | Node.js worker + queue (SQS) | Wei Chen |
| n8n | Per-BU search/mutate/report | n8n Enterprise, self-hosted Auckland | Rajesh Patel |
| Vault | Per-BU credentials | HashiCorp Vault | Sarah O'Connor |
| Audit log | Append-only search/mutate events | PostgreSQL + WORM bucket | Sarah O'Connor |
| RPA fallback | Partnerships / B2B (KAI-39) | Attended desktop, champion-in-the-loop | Wei Chen |

---

## 3. Status vocabulary (canonical)

Aligned to the as-is process so champions and Legal recognise the words:

| Status | Meaning | Typical system action |
|--------|---------|------------------------|
| `DELETED` | X removed from the list | Physical delete or unsubscribe |
| `CROSSED` | X retained but marked Do Not Contact | Suppression / DNC flag |
| `NA` | X not present | No mutation |
| `ERROR` | Worker failed; orchestrator retries then nudges champion | No mutation assumed |

A case is **terminal-success** only when all 15 BUs are `DELETED`, `CROSSED` or `NA`.

---

## 4. Sequence — happy path

```mermaid
sequenceDiagram
  participant M as Mailbox
  participant Q as Qualifier
  participant C as Case service
  participant PO as Privacy Office
  participant O as Orchestrator
  participant B as BU n8n agent
  participant S as Spreadsheet S

  M->>Q: new message
  Q->>Q: classify + extract X
  Q->>C: create case (SLA start = receivedAt)
  C->>S: dual-write tab (until M4)
  alt confidence < 0.80 or NEEDS_REVIEW
    C->>PO: HITL queue
    PO->>C: confirm OPT_OUT
  end
  C->>O: CaseConfirmed
  loop each of 15 BUs
    O->>B: WorkItem(X, idempotencyKey)
    B->>B: search / mutate
    B->>O: DELETED or CROSSED or NA
    O->>C: patch BU cell
  end
  O->>C: all terminal
  C->>PO: closure pack (summary + draft)
  PO->>M: send from privacyoffice@
  PO->>C: close + archive
```

Phase 3 (human chasing) is not a component. It is replaced by orchestrator timeouts (2h API, 8h RPA) and nudges.

---

## 5. BU integration pattern

Every n8n workflow implements the same contract (KAI-21):

1. `search(X)` → `{found: bool, recordIds[]}`
2. if found: `mutate(recordIds)` → `DELETED` or `CROSSED` based on a per-BU capability flag
3. else: `NA`
4. `report(status, timestamp, dryRun)`

Dry-run (`KAI-42`) short-circuits step 2.

| BU cluster | Fabric | Notes |
|------------|--------|-------|
| nzNews + Commercial | Salesforce REST | Shared org — **KAI-71 wrong BU write**; freeze ISS-07 |
| nzRadio + Subscriptions | Braze | In build KAI-32 |
| nzVideo | Adobe Campaign | In build KAI-33 |
| Marketing | Eloqua + Salesforce | Sprint 8 |
| Events | Eventbrite / Tessitura | Mixed API quality |
| Corp Comms, Regional, Sports, Lifestyle | Mailchimp | One shared account, three audiences — treat as three logical BUs |
| Advertising | Salesforce Sales Cloud | Legal question on CROSSED (KAI-83) |
| Customer Care | Zendesk suppressions | |
| Partnerships | HubSpot + spreadsheet | RPA, KAI-39 |
| Audience Insights | BigQuery flag | No email send; legal question |

---

## 6. Data residency and AI

**DEC-03:** Requester PII does not leave the Auckland region.

- MIME bodies, X, prompts, completions, traces: encrypted at rest in ap-southeast-2.
- Qualification uses an in-VPC model endpoint operated by AI CoE. No vendor SaaS LLM is permitted for production traffic containing X or mail bodies.
- Engineers in Wellington / Christchurch access the console over SSO; data does not replicate to their regions.
- Training labels were produced from an 18-month mailbox extract that never left Auckland (KAI-17).

---

## 7. Security notes (from KAI-81 threat model)

- Mailbox app permission is `Mail.Read` + `Mail.Send` scoped to the privacy mailbox, not the tenant.
- n8n execution logs redacted at info; PII only at debug behind break-glass.
- Console RBAC (KAI-62) live.
- Idempotency key = `hash(caseId, buId, X)` to prevent double delete on retry (KAI-23, in progress).

---

## 8. Transition

Until M4 Production, spreadsheet S remains the champion-visible source of truth (**DEC-06**). Case service dual-writes. Known defect: Graph retry can create duplicate tabs (**KAI-72**). After M4, S becomes a nightly archive export only.

---

## 9. Tech stack (locked)

| Layer | Choice |
|-------|--------|
| Console | React, Trident design system |
| Services | Node.js 20, TypeScript |
| Data | PostgreSQL 16 |
| Queue | AWS SQS |
| Integrations | n8n Enterprise self-hosted |
| ML | In-VPC classifier + extract (AI CoE platform) |
| Identity | Trident SSO (same IdP as nzNews / nzRadio / nzVideo) |
| Cloud | AWS ap-southeast-2 (Auckland) |
