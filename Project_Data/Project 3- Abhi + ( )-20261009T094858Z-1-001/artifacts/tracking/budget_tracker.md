# Project Kaitiaki — Budget tracker

**Currency:** NZD  
**Authorised envelope:** 500,000  
**Sponsor / budget owner:** Marcus Reid, Head of AI CoE  
**Cost centre:** AI-COE-2026-KAI  
**Baseline:** 17 Jul 2026 (M1)  
**As of:** 31 August 2026 actuals; forecast refreshed 4 September 2026  
**EAC:** 499,200 (**Green** — NZD 800 under envelope)

Personnel figures are Trident internal transfer-pricing (see [team_roster.md](../resources/team_roster.md)), not contractor invoices.

---

## 1. Envelope vs YTD vs EAC

| Category | Plan | YTD actual (to 31 Aug) | YTD plan (linear 13/26 wks) | Variance YTD | EAC | EAC vs plan |
|----------|------|------------------------|-----------------------------|--------------|-----|-------------|
| Personnel | 380,000 | 198,400 | 190,000 | **+8,400 over** | 392,000 | +12,000 |
| Infrastructure | 45,000 | 18,200 | 22,500 | −4,300 under | 42,500 | −2,500 |
| Software licences | 35,000 | 21,800 | 17,500 | **+4,300 over** | 38,200 | +3,200 |
| Travel | 10,000 | 2,400 | 5,000 | −2,600 under | 6,500 | −3,500 |
| Contingency | 30,000 | 4,000 drawn | — | 4,000 drawn | 20,000 expected draw | −10,000 unused |
| **Total** | **500,000** | **244,800** | **250,000** | **−5,200 under** | **499,200** | **−800** |

YTD is slightly **under** the linear plan because infrastructure and travel lag. The overrun risk is in personnel (Salesforce firefighting, extra labelling) and licences (n8n Enterprise + second Graph mailbox app). Contingency expected draw of 20,000 covers those overruns; 10,000 of contingency is forecast unused.

---

## 2. Personnel — monthly

Partial June (start 8 Jun). December is 4 working days to 4 Dec.

| Month | Plan | Actual / forecast | Notes |
|-------|------|-------------------|-------|
| Jun 2026 | 58,000 | 58,200 A | Discovery; 9.2 FTE ramping |
| Jul 2026 | 64,000 | 68,100 A | Labelling burst (Tomasz + Priya overtime) |
| Aug 2026 | 68,000 | 72,100 A | n8n + Salesforce sandbox; dry-run near-miss (BUG-10) |
| Sep 2026 | 64,000 | 64,400 F | Includes KAI-71 hotfix capacity |
| Oct 2026 | 62,000 | 62,000 F | Beta month |
| Nov 2026 | 54,000 | 54,200 F | Luca 40% after console ships; hypercare |
| Dec 2026 | 10,000 | 13,000 F | Handover week + residual |
| **Total** | **380,000** | **392,000** | **+12,000** absorbed from contingency |

YTD personnel actual Jun–Aug = 58,200 + 68,100 + 72,100 = **198,400**.

---

## 3. Infrastructure

AWS ap-southeast-2 (Auckland): ECS, RDS PostgreSQL, SQS, WORM bucket, VPC endpoints for the in-VPC model.

| Item | Plan | YTD | EAC |
|------|------|-----|-----|
| Compute (Fargate + GPU endpoint share) | 22,000 | 9,100 | 21,000 |
| RDS + backup | 8,000 | 3,400 | 7,800 |
| Storage / WORM audit | 6,000 | 2,200 | 5,400 |
| Networking / PrivateLink | 5,000 | 2,100 | 4,800 |
| Lower environments | 4,000 | 1,400 | 3,500 |
| **Total** | **45,000** | **18,200** | **42,500** |

Saving: model endpoint is shared with two other AI CoE programmes, so GPU is a cross-charge not a dedicated instance.

---

## 4. Software licences

| Item | Plan | YTD | EAC | Variance driver |
|------|------|-----|-----|-----------------|
| n8n Enterprise (self-hosted, 12 mo prepaid then pro-rated) | 18,000 | 12,000 | 18,000 | Prepaid Jun; 6-month project share |
| HashiCorp Vault (existing enterprise, project share) | 4,000 | 2,000 | 4,000 | On plan |
| Microsoft Graph extra unattended mailbox app | 2,000 | 3,600 | 3,600 | **Unplanned** — tenant policy required a second app registration |
| Salesforce / Braze / Adobe sandbox seats | 6,000 | 3,200 | 6,400 | Extra Marketing Cloud BU seat after KAI-71 |
| Design / a11y tooling | 2,000 | 1,000 | 2,000 | |
| Misc (PagerDuty, eval notebooks) | 3,000 | 0 | 4,200 | Eval harness GPU hours |
| **Total** | **35,000** | **21,800** | **38,200** | **+3,200** |

Approved 14 Aug 2026 by Marcus Reid (see [email_thread.md](../communications/email_thread.md) is a later thread; licence approval is DEC-08).

---

## 5. Travel

Auckland-based squad. Two trips planned: Wellington (Tomasz on-site labelling, July — done NZD 1,100) and a champion workshop that was replaced by video (saving). Remaining: Mei Lin / Adobe session in Auckland (hosts), and M4 go-live dinner. EAC 6,500.

---

## 6. Contingency

| Draw | Date | Amount | Reason | Approved by |
|------|------|--------|--------|-------------|
| C-01 | 28 Aug 2026 | 4,000 | Extra Salesforce sandbox + Rajesh overtime around BUG-10 | Marcus Reid |
| C-02 (committed) | 4 Sep 2026 | 6,000 | KAI-71 hotfix + second Marketing Cloud seat | Marcus Reid (steering pack) |
| C-03 (forecast) | Oct 2026 | 10,000 | RPA fallback (KAI-39) and residual connector overruns | Forecast only |
| **Expected total draw** | | **20,000** | | |
| Unused | | 10,000 | Held for M4 hypercare | |

YTD actual draw as of 31 Aug is **4,000** (C-01 only). C-02 hits September actuals.

---

## 7. Forecast remaining months (cash view)

| Month | Personnel | Infra | Licences | Travel | Contingency | Total |
|-------|-----------|-------|----------|--------|-------------|-------|
| Sep F | 64,400 | 6,200 | 4,800 | 800 | 6,000 | 82,200 |
| Oct F | 62,000 | 6,400 | 4,200 | 1,200 | 10,000 | 83,800 |
| Nov F | 54,200 | 6,200 | 4,200 | 1,500 | 0 | 66,100 |
| Dec F | 13,000 | 5,500 | 3,200 | 600 | 0 | 22,300 |
| **Remaining** | **193,600** | **24,300** | **16,400** | **4,100** | **16,000** | **254,400** |

YTD 244,800 + remaining 254,400 = **499,200**.

---

## 8. Planned vs actual by phase

Operating spend (ex-contingency) plus draws attributed to the phase that caused them. YTD actuals are through 31 Aug 2026 (M2 close + 31 Aug, first day of M3).

| Phase | Window | Plan (NZD) | Actual / EAC | Variance | Notes |
|-------|--------|------------|--------------|----------|-------|
| M1 Design | 8 Jun – 17 Jul | 95,000 | 96,000 A | +1,000 | Labelling OT (Tomasz 48h weeks) |
| M2 MVP | 20 Jul – 28 Aug | 125,000 | 148,800 A | +23,800 | n8n prepaid, extra Graph app, BUG-10, C-01 4,000. YTD ends here: 244,800 |
| M3 Beta | 31 Aug – 9 Oct | 140,000 | 118,000 F | −22,000 | C-02 6,000 (KAI-71). Plan row held remaining contingency |
| M4 Production | 12 Oct – 20 Nov | 95,000 | 92,000 F | −3,000 | Luca ramps down |
| M5 Handover | 23 Nov – 4 Dec | 45,000 | 44,400 F | −600 | Short month; C-03 residual if RPA overruns |
| **Total** | | **500,000** | **499,200** | **−800** | Envelope holds. Unused contingency sits in the M3 plan buffer |

M1 + M2 actuals = 96,000 + 148,800 = **244,800**, matching YTD in §1 (31 Aug is the Friday after M2; C-01 sits in M2).

Hours behind the personnel line: [Kaitiaki_timesheet.csv](Kaitiaki_timesheet.csv) — 4,434 hours through week ending 28 Aug; 4,818 through week ending 4 Sep.

## 9. Highlights

**Overruns**

- Personnel +12,000 EAC — labelling volume in July and Salesforce defect work in August/September. Not a headcount increase.
- Licences +3,200 EAC — second Graph app and extra Marketing Cloud BU seat after KAI-71.

**Savings**

- Infrastructure −2,500 — shared model endpoint.
- Travel −3,500 — champion workshop went virtual.
- Contingency −10,000 unused (forecast).

**Net:** NZD 800 under the 500,000 envelope. No request for additional funds as of 6 September 2026. If M3 slips and Sprint 13 becomes a full extra sprint, personnel would need a further ~13,000 — that would consume the remaining contingency and require a steering conversation.

---

## 10. Cross-references

- Plan totals: [project_plan.md](../planning/project_plan.md) §7.
- Decision to buy n8n Enterprise: [decisions_log.md](../decisions/decisions_log.md) DEC-01, DEC-08.
- Issue driving C-02: [issues_log.md](../issues/issues_log.md) ISS-04, JIRA KAI-71.
