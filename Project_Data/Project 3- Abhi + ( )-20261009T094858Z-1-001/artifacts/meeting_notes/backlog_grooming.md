# Backlog grooming — 2 September 2026

**Facilitator:** Priya Nair  
**Present:** Wei Chen, Rajesh Patel, Amelia Brooks, Tomasz Kowalski, Hannah Kim, Daniel Okonkwo  
**Skipped:** Luca (nzNews design crit), James (steering pack)

---

## Purpose

Re-order Sprint 7 leftovers and Sprint 8 given KAI-71 (raised yesterday) and Fiona’s dual-write complaint (ISS-08).

---

## Decisions in the room

1. **KAI-71** is the only Highest on the board. Rajesh’s Braze (KAI-32) continues in parallel; Adobe (KAI-33) drops to “if time” after Mei’s timeout (we did not yet have BUG-19; that landed 4 Sep and confirmed the drop).
2. **KAI-24** hook moves from CaseCreated → CaseConfirmed this sprint (ISS-08). Points already committed.
3. **KAI-22** will be split next grooming (confirmed 5 Sep after Fiona’s day-22 ping): old-thread nudge vs orchestrator timers.
4. **KAI-16** (SSO collisions) and **KAI-87** (te reo) are Sprint 8 candidates. Do not both fit with Tomasz also on KAI-70. Priya to take te reo to steering (ESC-05).
5. **KAI-53** SLA clock stays Sprint 8 Highest — cannot wait for Phase 4 epic to “start”.
6. **KAI-36** Advertising CRM stays blocked on KAI-83. No point grooming fields.

---

## Ready for Sprint 8 (draft)

| Key | Title | Points | Notes |
|-----|-------|--------|-------|
| KAI-16 | SSO identity collisions | 8 | Tomasz, unless KAI-87 is gated |
| KAI-34 | Marketing / Eloqua | 5 | Rajesh |
| KAI-35 | Events lists | 5 | Sarah |
| KAI-53 | 30-day SLA clock | 5 | Wei |
| KAI-87 | te reo Māori qualification | 5 | Pending steering |
| KAI-73 | Console matrix timeout | 2 | Amelia |
| BUG-15 | dd/MM dates | 1 | Luca |

---

## Parking lot

- BigQuery audience lists (KAI-85) — Anaru, not a sprint item until Legal speaks.
- Evidence pack (KAI-63) — Sprint 11; kill the leaky prototype now (ISS-13).
- Hypercare runbook (KAI-82) — Sprint 12.

---

## Quote of the session

**Wei Chen:** “If Grant does not give us a window, M3 is a story about eight other BUs, not a story about nzNews. Stop writing the slide as if Helen’s UAT is the milestone.”

Action: James to restate M3 in the 4 Sep RAG (done).
