# Project Kaitiaki — Issues log

**Owner:** James MacKenzie  
**As of:** 6 September 2026  
**Open:** 12 **Closed:** 3 **Total logged:** 15

Severity: 1 Critical / 2 High / 3 Medium / 4 Low.

| ID | Raised | Sev | Status | Owner | Title | Linked |
|----|--------|-----|--------|-------|-------|--------|
| ISS-01 | 24 Jun 2026 | 3 | Closed | Tomasz Kowalski | Mailbox extract delayed 4 days | KAI-17 |
| ISS-02 | 19 Aug 2026 | 2 | Closed | Sarah O'Connor | Vault lease expired mid-UAT | BUG-07 |
| ISS-03 | 26 Jun 2026 | 2 | Open | Wei Chen | Partnerships BU has no API | KAI-39, R-01 |
| ISS-04 | 1 Sep 2026 | 1 | Open | Rajesh Patel | Salesforce suppress wrote to Commercial BU | KAI-71, ESC-03, BUG-02 |
| ISS-05 | 31 Aug 2026 | 2 | Open | Tomasz Kowalski | Complaint emails classified as opt-out | KAI-70, BUG-01 |
| ISS-06 | 2 Sep 2026 | 3 | Open | Sarah O'Connor | Dual-write duplicates spreadsheet tabs | KAI-72, BUG-03 |
| ISS-07 | 21 Aug 2026 | 1 | Open | Priya Nair | CRM change-freeze vs Beta write needs | KAI-40, ESC-03 |
| ISS-08 | 1 Sep 2026 | 3 | Open | Amelia Brooks | Dual-write fires before HITL confirm | FR-07, conversation 2 |
| ISS-09 | 10 Aug 2026 | 2 | Open | Daniel Okonkwo | DELETED vs CROSSED legal semantics unsigned | KAI-83, R-06 |
| ISS-10 | 4 Sep 2026 | 2 | Open | Rajesh Patel | Adobe Campaign search timeout at 2.1M profiles | BUG-19, KAI-33 |
| ISS-11 | 5 Sep 2026 | 2 | Open | Priya Nair | Manual case at day 22 (Partnerships on leave) | KAI-22, R-03 |
| ISS-12 | 3 Sep 2026 | 4 | Open | Luca Moretti | Console locale (US dates) and matrix timeout | BUG-15, KAI-73 |
| ISS-13 | 2 Sep 2026 | 3 | Open | Daniel Okonkwo | Evidence-pack prototype leaked MIME to auditor | BUG-18, KAI-63 |
| ISS-14 | 28 Aug 2026 | 4 | Open | Sarah O'Connor | Plus-addressing treated as distinct X | BUG-12, KAI-19 |
| ISS-15 | 12 Aug 2026 | 2 | Closed | Sarah O'Connor | SLA clock used processor local time | BUG-09 |

---

## ISS-01 — Mailbox extract delayed 4 days (Closed)

**Raised:** 24 Jun 2026 by Tomasz Kowalski  
M365 legal-hold export for the 18-month `privacyoffice@` corpus slipped because eDiscovery needed Catherine Ng’s countersign. Recovered inside Sprint 3; labelling finished 16 Jul. **Closed 17 Jul.** Contributed to the brief Amber in the 10 Jul RAG.

## ISS-02 — Vault lease expired mid-UAT (Closed)

**Raised:** 19 Aug 2026 by Hannah Kim  
Default 90-day Salesforce sandbox lease died during Helen’s first dry-run. **Closed 21 Aug** with 365-day UAT leases and a calendar rotation (BUG-07).

## ISS-03 — Partnerships BU has no API (Open)

**Raised:** 26 Jun 2026 by Rajesh Patel  
David Okoye’s lists live in HubSpot (no SLA) plus a spreadsheet. Cannot meet FR-15 without attended RPA (KAI-39, Sprint 10). Meanwhile ISS-11 shows the as-is process failing when he is on leave. **Plan:** RPA with champion confirmation; until then Priya’s Sprint 8 nudge bot (split of KAI-22) covers the old thread. Owner: Wei Chen.

## ISS-04 — Salesforce suppress wrote to Commercial BU (Open)

**Raised:** 1 Sep 2026 by Helen Croft  
Live UAT write set DNC on a Commercial lead. Highest. Connector failed UAT. Fix in Review (KAI-71). **Resolution plan:** vault-driven BU ID + payload assertion; extra MC seat (C-02 NZD 6,000); no live write until Grant’s window (ISS-07). See [email_thread.md](../communications/email_thread.md).

## ISS-05 — Complaint emails classified as opt-out (Open)

**Raised:** 31 Aug 2026 by Fiona Walsh  
False positives at scores 0.81–0.84 auto-confirmed. Threshold raised to 0.90 the same day; complaint-negative class in Sprint 7 (KAI-70). Dual-write re-hooked to CaseConfirmed (ISS-08). Recall sampling (KAI-15) continues — do not trade misses for fewer FPs.

## ISS-06 — Dual-write duplicates spreadsheet tabs (Open)

**Raised:** 2 Sep 2026 by Priya Nair  
Graph 429 retry redelivers; case service not keyed on `internetMessageId`. Champions see two tabs for one X. Sarah targeting Sprint 7 (KAI-72, KAI-19, KAI-23).

## ISS-07 — CRM change-freeze vs Beta write needs (Open)

**Raised:** 21 Aug 2026 (warning), hard on 2 Sep by Grant Holloway  
Shared Salesforce org frozen through 19 Sep. Blocks Helen’s re-UAT even after KAI-71. Escalated ESC-03. Steering 11 Sep will pick: 48-hour window week of 14 Sep, or M3 at 6/15 BUs with nzNews slipping.

## ISS-08 — Dual-write fires before HITL confirm (Open)

**Raised:** 1 Sep 2026 by Fiona Walsh  
False-positive cases were already creating tabs. Amelia moving the hook from CaseCreated → CaseConfirmed. Depends on ISS-05 threshold change. Target: Sprint 7.

## ISS-09 — DELETED vs CROSSED legal semantics unsigned (Open)

**Raised:** 10 Aug 2026 by Daniel Okonkwo  
Braze unsubscribe is a suppression (BUG-14). Salesforce Sales Cloud CROSSED may not stop all “direct email from any corporate function”. Workshop with Catherine Ng **11 Sep** after steering (KAI-83). Blocks advertising connector design (KAI-36).

## ISS-10 — Adobe Campaign search timeout (Open)

**Raised:** 4 Sep 2026 by Mei Lin  
Generic profile walk on 2.1M records. Switch to email-indexed lookup (BUG-19). Hannah has removed Adobe from Sprint 7 UAT board.

## ISS-11 — Manual case at day 22 (Open)

**Raised:** 5 Sep 2026 by Fiona Walsh  
As-is process, Partnerships champion on leave — the failure mode Kaitiaki is funded to kill. Daniel shadowing for the evidence pack. Priya splitting KAI-22 so a nudge bot covers **non-onboarded** BUs from Sprint 8, not waiting for M3.

## ISS-12 — Console locale and matrix timeout (Open)

**Raised:** 3 Sep 2026 by Luca Moretti / Fiona  
US date picker (BUG-15) and N+1 matrix query (KAI-73). Low severity at current volume. Sprint 8.

## ISS-13 — Evidence-pack prototype leaked MIME (Open)

**Raised:** 2 Sep 2026 by Anaru Te Rangi  
Auditor role saw full body. Prototype will not ship. Fold redaction into KAI-63. Do not demo this build.

## ISS-14 — Plus-addressing treated as distinct X (Open)

**Raised:** 28 Aug 2026 by Priya Nair  
`jane+news@` vs `jane@`. Parked behind KAI-19. Low volume.

## ISS-15 — SLA clock used processor local time (Closed)

**Raised:** 12 Aug 2026 by Daniel Okonkwo  
Would have understated the 30-day clock. Fixed mvp-0.7 (BUG-09). **Closed 14 Aug.** Cited in M2 acceptance as a condition that must not regress.
