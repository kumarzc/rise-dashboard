# Kaitiaki retrospective — Sprint 4

**Window:** 20–31 July 2026  
**Date:** 31 July 2026, 15:00 NZST  
**Facilitator:** James MacKenzie  
**Present:** full squad except Luca (60%, nzNews crit)  
**Format:** well / not / change

---

## What went well

- Classifier v1 exists and is in-VPC (DEC-02 + DEC-03). Precision cleared 0.95; recall 0.97 and climbing.
- Vault (KAI-41) landed. No secrets in canvases — in theory.
- BUG-06 (training-split recall) was caught in review, not in steering. The Sprint 3 action on the eval harness paid off.

## What didn’t

- Recall still short of 0.98. Legal bias is “misses are Sev-1”; we are not there.
- Vault done, but **Salesforce BU IDs** are still in a Google doc from Grant, not in vault. (This action is the seed of KAI-71.)
- Luca missed both weeks of UX on HITL; Amelia designing in the gap.

## Actions

| Action | Owner | Status by Sprint 7 |
|--------|-------|--------------------|
| Put every BU identifier in vault, no canvas defaults | Sarah O'Connor / Rajesh Patel | **Missed for Salesforce.** Restated in s06. Failed in KAI-71. |
| Raise auto-confirm threshold discussion with Fiona | Priya Nair | Not done until ISS-05 (1 Sep) — too late, two FPs auto-confirmed |
| HITL empty states: Luca 3 Aug workshop | Luca Moretti | Done; operators liked them at M2 demo |

**Shipped:** KAI-10, KAI-18, KAI-41.
