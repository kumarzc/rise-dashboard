# Kaitiaki — Code / quality metrics

**As of:** 5 September 2026 (Sprint 7)  
**Owner:** Wei Chen  
**CI:** GitHub Actions on `main` + `release/m2`. Coverage via Jest (TS) and pytest (classifier). Sonar-equivalent is the AI CoE quality gate (coverage, duplication, high findings).

Shipped surface is M2 intake + partial n8n + console WIP. Numbers are for **this** repo, not Trident product apps.

---

## 1. Size

| Component | Language | LOC (prod) | LOC (test) | Notes |
|-----------|----------|------------|------------|-------|
| Graph poller + case service | TypeScript | 6,840 | 3,210 | Includes dual-write |
| Orchestrator | TypeScript | 3,160 | 1,540 | Idempotency in flight (KAI-23) |
| Console (React) | TypeScript / TSX | 5,920 | 1,180 | Matrix N+1 (KAI-73) |
| Qualification + extract | Python | 4,180 | 2,640 | Eval harness included in test |
| n8n helper lib (not canvases) | TypeScript | 1,240 | 620 | Canvases JSON not counted as LOC |
| Shared (vault client, audit, types) | TypeScript | 2,110 | 890 | |
| **Total** | | **23,450** | **10,080** | **33,530 including tests** |

n8n canvases: 6 workflows (skeleton, Salesforce, Braze WIP, Adobe WIP, dry-run path, notify). Not LOC.

---

## 2. Coverage

| Component | Line coverage | Gate | Status |
|-----------|---------------|------|--------|
| Case service + poller | 81% | 75% | Pass |
| Orchestrator | 71% | 70% | Pass (thin) |
| Console | 54% | 60% | **Fail gate — waived Sprint 7** (UI WIP) |
| Classifier + extract | 86% | 80% | Pass |
| n8n helper | 77% | 75% | Pass |
| **Weighted** | **72%** | 70% overall | Pass overall; console waiver logged |

Held-out mailbox eval (not unit coverage): precision 0.94, recall 0.97 vs targets 0.95 / 0.98. False positives driving KAI-70.

---

## 3. Quality gate / reviews (last 30 days)

| Metric | Value |
|--------|-------|
| PRs merged | 41 |
| PRs with ≥1 review | 41 (required) |
| Median time-to-first-review | 4.5 h |
| Change-failure (bugs that escaped to UAT) | 4 (BUG-09, BUG-10, BUG-11, KAI-71) |
| Duplication (TS) | 4.8% |
| High findings open | 2 (console a11y colour contrast; Salesforce node uses API v59 pinned) |

---

## 4. Sample code-review comments

Kept as unstructured quality signal (synth: “code review comments”).

**PR-118 · `n8n-salesforce-update` · Wei Chen → Rajesh Patel · 25 Aug 2026**  
> Dry-run cannot be a query param the vendor node is free to ignore. Split the canvas: search-only path vs mutate path. If UAT is a live write, I want the mutate path off the board. (Became BUG-10, then the Sprint 6 retro action, then **still** KAI-71 because the BU ID was a default on the mutate path.)

**PR-126 · `eval-harness` · Wei Chen → Tomasz Kowalski · 22 Jul 2026**  
> `KAITIAKI_SPLIT` defaults to `train` when unset in CI. That is how we published recall 0.99. Fail the job if the env is missing. (BUG-06, fixed ml-0.5.)

**PR-141 · `case-sla-start` · Daniel Okonkwo → Sarah O'Connor · 12 Aug 2026**  
> `new Date()` is the processor clock. Statutory start is `receivedAt` on the Graph message. This would have understated the 30-day clock. (BUG-09, ISS-15.)

**PR-155 · `console-send` · Wei Chen → Amelia Brooks · 7 Aug 2026**  
> Engineer role still has `Mail.Send` via the app permission. Send has to be a Privacy Office operator action, full stop. (BUG-11, DEC-05.)

**PR-172 · `sf-bu-assert` · Hannah Kim → Rajesh Patel · 4 Sep 2026**  
> Assertion has to compare `record.businessUnitId` to vault `expectedBuId` **before** the update node, and the expected ID must not have a fallback. If vault is empty, fail. This is the KAI-71 fix; do not merge with a default.

**PR-174 · `adobe-search` · Mei Lin (champion, via Hannah) · 4 Sep 2026**  
> Do not walk `profile` at 2.1M. Use the email-indexed query in the Campaign doc I sent. Timeout is not “ERROR later”; it is a hung worker. (BUG-19.)
