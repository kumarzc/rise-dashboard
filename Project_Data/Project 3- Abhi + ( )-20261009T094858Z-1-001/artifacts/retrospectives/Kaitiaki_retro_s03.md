# Kaitiaki retrospective — Sprint 3 (M1)

**Window:** 6–17 July 2026  
**Date:** 17 July 2026, 15:30 NZST  
**Facilitator:** James MacKenzie  
**Present:** full squad; Marcus Reid last 20 minutes  
**Format:** well / not / change

---

## What went well

- M1 on the date: residency (DEC-03), n8n (DEC-01), 15-BU scope (DEC-04), threat model (KAI-81), Graph poller (KAI-14).
- Extract delay (ISS-01) was recovered inside the sprint — Tomasz overtime (timesheet WE 10 Jul and 17 Jul at 48h).
- Marcus sat in the fabric decision rather than relitigating in steering (Slack 16 Jul).

## What didn’t

- Labelling started four days late. Quality of v1 labels is “good enough for M1”, not good enough for 0.98 recall.
- DEC-04 (all 15 BUs) was the right legal call and the wrong schedule fantasy if Rajesh stays single-threaded.
- Remote pairing (Tomasz Wellington) on the extract was clumsy; PII must stay in Auckland so he screenshares a VPC desktop.

## Actions

| Action | Owner | Status by Sprint 7 |
|--------|-------|--------------------|
| Guidelines v2 with Fiona before classifier lock | Priya Nair | Done Sprint 5 (KAI-84) — arrived late and forced relabel (see s06) |
| Do not staff a second integration engineer yet; revisit at M2 | Marcus Reid | Not revisited. Rajesh still the conveyor. R-01 live. |
| Eval harness must fail if split env missing | Tomasz Kowalski | Done after BUG-06 in Sprint 4 |

**Shipped:** M1 baseline. Project plan v1.0.
