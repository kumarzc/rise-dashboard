# Kaitiaki retrospective — Sprint 6 (M2)

**Window:** 17–28 August 2026  
**Date:** 28 August 2026, 15:00 NZST  
**Facilitator:** James MacKenzie  
**Present:** full squad + Fiona Walsh (first hour)  
**Format:** well / not / change

Canonical retro for M2. (Older pointer: `meeting_notes/retro_s6.md`.)

---

## What went well

- HITL queue (KAI-13) was usable by Fiona’s operators on first demo. Luca’s empty states helped.
- Dry-run mode (KAI-42) existed. Hannah’s insistence after a gut feel about Salesforce updates paid off — we later found BUG-10 the same week.
- Vault (KAI-41) and RBAC (KAI-62) closed. Security stories did not slip behind features.
- M2 accepted on the date. Not a fake acceptance: mailbox → case is real in UAT.

## What didn’t

- BUG-10: dry-run still called Salesforce update with `dryRun=true` **ignored** by the node. Sandbox only; still a near-miss. “Dry-run” as a query param is not a control. Sprint 4 already said vault-the-BU-ID; we still had a canvas default.
- Labelling guidelines v2 (KAI-84) landed mid-sprint and forced Tomasz to relabel. Sprint 3 asked for v2 *before* classifier lock — it arrived in Sprint 5/6.
- Salesforce sandbox mapping was “Grant’s notes in a doc”. No one owned a BU ID as a vault secret. **This is the seed of KAI-71 in Sprint 7.**
- Dual-write to S was treated as a chore, not a product surface. Champions were not in the demo.
- Daniel found BUG-09 (SLA clock) in compliance review, not in a test. NFR-10 / FR-06 not in Hannah’s pack.

## What we’ll change (Sprint 7)

| Action | Owner | Check (as of 6 Sep) |
|--------|-------|---------------------|
| Dry-run must be a **separate n8n path** with no update node, not a flag | Rajesh Patel | Done 27 Aug; UAT script asserts. Live write still used mutate path — KAI-71. |
| Every BU ID / account ID lives in vault, never in a canvas default | Sarah O'Connor | **Failed for Salesforce.** KAI-71 used Commercial BU ID from Grant’s notes. |
| Champions invited to the Friday demo, not just operators | Priya Nair | Helen invited 1 Sep — and found KAI-71. Action worked; the bug was real. |
| Compliance cases (SLA start, residency, Send RBAC) in the regression pack | Hannah Kim + Daniel Okonkwo | Pack updated |
| Dual-write demo’d with a real champion screen-share | Amelia Brooks | Planned 4 Sep; slipped after KAI-71 |

## Fiona’s note

> “I will accept a slower HITL queue. I will not accept a missed opt-out or a write to the wrong list. Please build like Legal is in the room, because we are.”

Logged against R-02 and R-06.

---

## Shipped in Sprint 6

KAI-13 HITL, KAI-21 contract, KAI-31 nzNews connector (coded, UAT pending), KAI-42 dry-run. M2 milestone **Amber-done**.

## Through-line to Sprint 7

The two open actions (vault BU IDs; dry-run as a real control) are exactly ISS-04 / KAI-71. This retro predicted the incident and did not prevent it.
