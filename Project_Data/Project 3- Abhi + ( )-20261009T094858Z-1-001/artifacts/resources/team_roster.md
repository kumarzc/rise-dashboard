# Project Kaitiaki — Team roster and stakeholders

**As of:** 6 September 2026  
**Delivery model:** Dedicated AI CoE squad, embedded Privacy Office product owner, Scrum  
**Location:** Auckland (primary). Two remote: Tomasz Kowalski (Wellington), Daniel Okonkwo (Christchurch). All processing of requester PII is constrained to the Auckland region (see DEC-03).

---

## 1. Delivery team

| Name | Role | Email | YoE | Allocation | Start | Day rate (loaded, NZD) | Notes |
|------|------|-------|-----|------------|-------|------------------------|-------|
| Priya Nair | Product Owner | priya.nair@trident.co.nz | 12 | 100% | 8 Jun 2026 | 760 | Seconded from Privacy Office; previously ran DSAR ops |
| James MacKenzie | Scrum Master | james.mackenzie@trident.co.nz | 9 | 80% | 8 Jun 2026 | 680 | 20% on AI CoE PMO; RAID and steering packs |
| Wei Chen | Tech Lead / AI Engineer | wei.chen@trident.co.nz | 14 | 100% | 8 Jun 2026 | 960 | Orchestrator, threat model, RPA fallback |
| Sarah O'Connor | Backend Engineer | sarah.oconnor@trident.co.nz | 7 | 100% | 8 Jun 2026 | 800 | Case service, Graph, vault, audit log |
| Rajesh Patel | Integration Engineer | rajesh.patel@trident.co.nz | 8 | 100% | 8 Jun 2026 | 800 | n8n fabric; Salesforce / Braze / Adobe |
| Amelia Brooks | Full-stack Engineer | amelia.brooks@trident.co.nz | 5 | 100% | 8 Jun 2026 | 800 | Console, HITL queue, closure pack |
| Tomasz Kowalski | ML Engineer | tomasz.kowalski@trident.co.nz | 10 | 100% | 8 Jun 2026 | 960 | Classifier, extract-X, eval harness. Wellington; model training in Auckland VPC |
| Hannah Kim | QA Engineer | hannah.kim@trident.co.nz | 6 | 100% | 8 Jun 2026 | 640 | Champion UAT, dry-run, regression |
| Daniel Okonkwo | QA / Privacy Compliance Tester | daniel.okonkwo@trident.co.nz | 8 | 80% | 8 Jun 2026 | 640 | Sampling, evidence pack, legal liaison. Christchurch |
| Luca Moretti | UX Designer | luca.moretti@trident.co.nz | 11 | 60% | 8 Jun 2026 | 720 | Console UX, requester templates, WCAG. Shared with nzNews app redesign |

**Headcount:** 10 named. **FTE:** 9.2. All on Trident payroll except as noted; rates above are loaded internal cost used in the budget tracker, not contractor invoices.

---

## 2. Sponsors and control functions

| Name | Role | Email | Organisation | Involvement |
|------|------|-------|--------------|-------------|
| Fiona Walsh | Head of Privacy Office — Business Sponsor | fiona.walsh@trident.co.nz | Privacy Office | Steering; signs M2/M3/M4; HITL operating model |
| Marcus Reid | Head of AI CoE — IT Sponsor | marcus.reid@trident.co.nz | AI Centre of Excellence | Steering; budget owner; n8n Enterprise licence |
| Catherine Ng | General Counsel | catherine.ng@trident.co.nz | Legal | DELETED vs CROSSED semantics; OPC response posture |
| Anaru Te Rangi | Privacy Officer / DPO | anaru.terangi@trident.co.nz | Privacy Office | Privacy Act 2020 interpretation; evidence pack schema |
| Grant Holloway | CRM Platform Owner | grant.holloway@trident.co.nz | Commercial Technology | Salesforce change windows; KAI-71 / ESC-03 |

---

## 3. BU privacy champions (the 15)

The as-is process fans identity X to 15 champions via spreadsheet S. In the to-be process they become **UAT owners and exception handlers**, not the happy-path operators.

| # | Business unit | Champion | Email | System of record | Connector status (6 Sep) |
|---|----------------|----------|-------|------------------|--------------------------|
| 1 | nzNews | Helen Croft | helen.croft@trident.co.nz | Salesforce Marketing Cloud | UAT in Sprint 7; defect KAI-71 |
| 2 | nzRadio | Ben Al-Rashid | ben.alrashid@trident.co.nz | Braze | In build (KAI-32) |
| 3 | nzVideo | Mei Lin | mei.lin@trident.co.nz | Adobe Campaign | In build (KAI-33) |
| 4 | Marketing (corporate) | Sinead Burke | sinead.burke@trident.co.nz | Salesforce + Eloqua | Sprint 8 (KAI-34) |
| 5 | Subscriptions | Nico Visser | nico.visser@trident.co.nz | Recurly + Braze | Sprint 8 |
| 6 | Events & ticketing | Aroha Bennett | aroha.bennett@trident.co.nz | Eventbrite / Tessitura | Sprint 8 (KAI-35) |
| 7 | Corporate Comms | Paul Rankin | paul.rankin@trident.co.nz | Mailchimp (corp) | Sprint 9 |
| 8 | Advertising / sales outreach | Jess Huang | jess.huang@trident.co.nz | Salesforce Sales Cloud | Sprint 9 (KAI-36) |
| 9 | Partnerships / B2B | David Okoye | david.okoye@trident.co.nz | Spreadsheet + HubSpot (no API SLA) | Sprint 10 RPA (KAI-39) |
| 10 | Audience Insights | Priya Nair (interim) | priya.nair@trident.co.nz | BigQuery audience lists | Sprint 9 — read-only suppress flag |
| 11 | Commercial | Grant Holloway (delegate: Kiran Shah) | kiran.shah@trident.co.nz | Salesforce (shared with nzNews) | Blocked on freeze |
| 12 | Regional News | Tama Wirepa | tama.wirepa@trident.co.nz | Shared Mailchimp | Sprint 10 (KAI-38) |
| 13 | Sports | Lila Forsyth | lila.forsyth@trident.co.nz | Shared Mailchimp | Sprint 10 (KAI-38) |
| 14 | Lifestyle | Anika Rao | anika.rao@trident.co.nz | Shared Mailchimp | Sprint 10 (KAI-38) |
| 15 | Customer Care | Omar Farouk | omar.farouk@trident.co.nz | Zendesk | Sprint 9 (KAI-37) |

---

## 4. RACI (compressed)

| Activity | Priya | Wei | Rajesh | Tomasz | Amelia | Hannah | Fiona | Catherine |
|----------|-------|-----|--------|--------|--------|--------|-------|-----------|
| Qualify / extract model | A | C | I | R | I | C | C | I |
| Orchestrator / agent contract | C | A/R | C | I | C | C | I | I |
| n8n BU connectors | C | C | A/R | I | I | C | I | I |
| Console / HITL | A | C | I | I | R | C | C | I |
| Closure pack copy | A | I | I | I | R | C | A (send) | C |
| Legal semantics DELETED/CROSSED | C | C | I | I | I | C | C | A |
| UAT with champions | C | I | C | I | I | R | I | I |
| Production go-live | A | R | R | C | R | R | A | C |

R = Responsible, A = Accountable, C = Consulted, I = Informed.

---

## 5. Contact conventions

- Delivery chat: Slack `#kaitiaki-dev`, `#kaitiaki-privacy-office`.
- Incidents affecting live mailbox processing: page Wei Chen (primary) / Sarah O'Connor (deputy).
- Statutory clock (case ≥ 20 days open): Priya Nair + Fiona Walsh, same day.
- External requester replies always send from `privacyoffice@trident.co.nz`, never from a developer address.
