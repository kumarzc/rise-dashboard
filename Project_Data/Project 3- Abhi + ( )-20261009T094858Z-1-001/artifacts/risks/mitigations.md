# Project Kaitiaki — Mitigations and contingencies

**Owner:** Wei Chen (technical) / James MacKenzie (RAID)  
**As of:** 6 September 2026  
**Register:** [risk_register.csv](risk_register.csv)

Each risk has a **mitigation** (reduce probability or impact now) and a **contingency** (if it fires). Current issues that instantiate a risk are listed under “Live actions”.

---

## R-01 — 15-system heterogeneity (score 20, Active)

**Mitigation**

- One BU agent contract (`DELETED | CROSSED | NA` + timestamp) — KAI-21 done.
- Shared n8n skeleton so Rajesh is not inventing 15 canvases — KAI-30 done.
- Dry-run that cannot write — KAI-42 done (after BUG-10 near-miss).
- Partnerships explicitly on RPA, not a fake API — KAI-39, DEC-04.
- M3 criterion restated so a freeze does not silently fail the milestone — ESC-03.

**Contingency**

- Ship Beta with the three products (nzNews, nzRadio, nzVideo) plus any corporate list that is already on Mailchimp, and keep champions on spreadsheet S for the rest. Statutory bar is then **not** met; Fiona must accept residual manual coverage in writing.
- Buy a time-boxed integration contractor from contingency if Rajesh is still the single conveyor in October.

**Live actions:** ISS-04, ISS-07, ISS-10, KAI-32, KAI-33, KAI-40.

---

## R-02 — Classifier miss (score 15, Active)

**Mitigation**

- Recall ≥ 0.98 on held-out 18-month sample; legal bias: false positives over misses (FR-03, NFR-09).
- Auto-confirm threshold raised 1 Sep from 0.80 → 0.90 (ISS-05).
- HITL queue (KAI-13) done.
- Weekly missed-opt-out sampling (KAI-15) in Sprint 7 — Daniel, n = 140.
- Guidelines v2: product-specific unsubscribes are full opt-outs (KAI-84, BUG-20).

**Contingency**

- Any suspected miss is a Sev-1: Priya + Fiona same day; case opened manually; model rolled back to last eval-green.
- If KAI-15 finds a miss rate above 2%, freeze auto-confirm and run 100% HITL until Tomasz ships a fix (capacity: Fiona has agreed 30% more reviews).

**Live actions:** KAI-70 / ISS-05 (false positives — opposite error, still a quality signal); KAI-87 te reo gap; ESC-05.

---

## R-03 — Champion absence / sheet access (score 16, Active)

**Mitigation**

- Eliminate Phase 3 chasing: KAI-22 split on 5 Sep into (a) nudge bot on the **old** master thread for BUs not on n8n, Sprint 8, and (b) orchestrator timers for onboarded BUs, Sprint 9.
- Deputies: each champion has a named backup (Helen → deputy on nzNews desk; Partnerships still weak — David Okoye’s backup is Priya interim, which does not scale).
- Dual-write only after HITL confirm so champions are not chasing ghosts (ISS-08).

**Contingency**

- Privacy Office operator executes the BU search from the console “act as champion” role (RBAC already has champion; operator-assume is a Sprint 8 story if ISS-11 recurs).
- For Partnerships, Priya runs the spreadsheet personally until RPA (the current de-facto contingency — already firing on ISS-11).

**Live actions:** ISS-11 (day-22 manual case), ISS-03.

---

## R-04 — Spreadsheet dual-write trains distrust (score 9, Monitoring)

**Mitigation**

- DEC-06: S is transition UI until M4, then nightly archive export only.
- Idempotent case keys on `internetMessageId` (KAI-72, KAI-19, KAI-23) in Sprint 7.
- ISS-08 hook move: no tab until a human confirms OPT_OUT.

**Contingency**

- If duplicate tabs continue after Sprint 7, stop dual-write and give champions read-only console access early (RBAC done, console matrix not — KAI-60). Would pull console completion forward at the expense of Braze/Adobe.

**Live actions:** ISS-06, ISS-08, KAI-24.

---

## R-05 — Cutover straddling live 30-day cases (score 15, Monitoring)

**Mitigation**

- A case is **either** manual **or** Kaitiaki. No dual-mutation. Flag on the spreadsheet tab.
- SLA start is `receivedAt`, not processor time (BUG-09 / ISS-15 closed).
- Live customer X is excluded from Grant’s write window (Marcus’s mail, 4 Sep).
- Hypercare runbook KAI-82 in Sprint 12.

**Contingency**

- If a straddling case is mutated twice, treat as Sev-1, reverse the extra mutation, disclose internally to Anaru. If a straddling case is mutated by neither, Fiona sends a manual reply the same day and we file ISS.

**Live actions:** none currently — monitoring until M4. ISS-11 is still fully manual.

---

## R-06 — DELETED vs CROSSED semantics (score 15, Active)

**Mitigation**

- Do not invent meanings. Status vocabulary is the as-is words (architecture §3).
- KAI-83 workshop 11 Sep with Catherine Ng; KAI-85 BigQuery with Anaru.
- Braze unsubscribe remapped to CROSSED before UAT (BUG-14).
- Advertising connector (KAI-36) stays To Do until the opinion.

**Contingency**

- If Legal says CROSSED on Sales Cloud is insufficient, that BU stays manual (champion-executed) through M4 and we re-scope rather than ship a control that does not control.

**Live actions:** ISS-09, BUG-14, KAI-83, KAI-85.

---

## R-07 — PII leaves Auckland (score 10, Monitoring)

**Mitigation**

- DEC-03: in-VPC model only. No vendor SaaS LLM on production traffic containing X or bodies.
- Threat model accepted (KAI-81).
- n8n info logs redacted; debug is break-glass.
- Remote engineers (Tomasz Wellington, Daniel Christchurch) use SSO; no regional replica.
- ESC-01 conditions on the labelling extract still apply.

**Contingency**

- If a leak is suspected: disable poller, rotate vault, notify Anaru and Catherine the same day. OPC notification is Legal’s call (precedent: ESC-04 was internal-only because it was a test identity).

**Live actions:** none. ISS-13 (MIME in auditor prototype) is a **console** leak of body to a privileged role, not a residency breach — still closed out via KAI-63 redaction.

---

## Issue-driven actions (not in the register)

| Issue | Action this week | Owner |
|-------|------------------|-------|
| ISS-04 / KAI-71 | PR with BU assertion; extra MC seat (C-02) | Rajesh Patel |
| ISS-07 / ESC-03 | Monday call Grant; steering 11 Sep option 1 vs 2 | Marcus Reid / Fiona Walsh |
| ISS-05 / KAI-70 | Complaint-negative class | Tomasz Kowalski |
| ISS-10 / BUG-19 | Adobe keyed lookup | Rajesh Patel |
| ISS-11 | Shadow day-22 case; split KAI-22 | Daniel Okonkwo / Priya Nair |
| ISS-13 | Kill prototype; redaction in KAI-63 | Daniel Okonkwo |
