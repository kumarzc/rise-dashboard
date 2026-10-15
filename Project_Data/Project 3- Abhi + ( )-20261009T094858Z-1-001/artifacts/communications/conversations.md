# Project Kaitiaki — Slack conversations

Synthetic but grounded in the live RAID items as of early September 2026. Times are NZST. Channels are real names used by the squad.

---

## 1. `#kaitiaki-dev` — Daily standup, 4 Sep 2026 09:17

**james.mackenzie** 09:17  
standup whenever you’re green. yesterday / today / blockers. keep it short — steering pack is due 16:00.

**wei.chen** 09:18  
y: orchestrator fan-out now writes idempotency keys (KAI-23) — retries no longer double-spawn.  
t: wire completion event into case service so Amelia’s matrix can light up.  
blockers: none on orch. watching Rajesh.

**rajesh.patel** 09:18  
y: isolated KAI-71. we were writing `BusinessUnitId` for Commercial, not nzNews MC. copy-paste from Grant’s sandbox notes. fix is in review.  
t: get Helen to re-run UAT **if** Grant lets us write again. also Braze mapping — Ben is right, unsubscribe = CROSSED not DELETED (BUG-14).  
blockers: freeze. I cannot push a second write without ESC-03 moving.

**sarah.oconnor** 09:19  
y: audit log now records system name on NA (BUG-13). started internetMessageId idempotency for KAI-72.  
t: finish that + vault lease check.  
:warning: Graph still 429s around 08:00 when the mailbox digest lands. poller backs off but that’s how we got duplicate tabs.

**amelia.brooks** 09:19  
y: 15-BU matrix renders for 40 cases then dies (KAI-73). need a join not 15 queries.  
t: that, and dual-write (KAI-24) once Sarah’s idempotency lands.  
no blocker if KAI-71 stays in Review.

**tomasz.kowalski** 09:20  
y: dumped the 12 complaint false-positives Fiona flagged. they cluster on “stop charging me” / “cancel my sub”.  
t: add a billing-complaint negative class; will drop precision a hair, recall should hold. KAI-70.  
also need a call on te reo (KAI-87) — don’t want to pretend we cover it.

**hannah.kim** 09:20  
y: paused Helen UAT (KAI-80) after the Commercial lead got suppressed. she is not happy and I don’t blame her.  
t: re-write the UAT script with an explicit BU assertion. dry-run is not enough — BUG-10 already taught us that.  
blocker: same as Rajesh.

**daniel.okonkwo** 09:21  
y: started KAI-15 sample (n=140, last 90 days). 2 possible missed opt-outs — both te reo-ish / mixed.  
t: sit with Anaru this afternoon. KAI-83 pack for Catherine is a draft.

**luca.moretti** 09:21  
y: Fiona’s two operators walked the console. they want the SLA clock on the list view not buried in the case. easy. date picker is US format :facepalm: BUG-15.  
t: that + requester email skeleton so we’re not inventing copy in Sprint 10.

**priya.nair** 09:22  
thanks all. I will take freeze + Helen to Fiona before steering. please nobody ping Grant directly — that’s ESC-03, not Slack.  
:white_check_mark: 4  
:eyes: 2

---

## 2. `#kaitiaki-privacy-office` — False positives, 1 Sep 2026 14:41

**fiona.walsh** 14:41  
Priya — two cases landed in the HITL queue this morning that are **not** opt-outs. One is a man in Hamilton complaining the nzNews app crashed. One is “please stop sending me the racing tips I never signed up”. The second is arguably us, the first is a product complaint.  
I thought the model was supposed to be conservative on misses, not vacuum the whole mailbox into cases.

**priya.nair** 14:44  
confirming. both scored 0.81 and 0.84 so they skipped NEEDS_REVIEW (threshold 0.80). I’ve asked Tomasz to raise auto-confirm to 0.90 until we have a complaint class. The racing-tips one **is** an opt-out under Anaru’s reading — all BUs, not just racing. That’s guidelines v2 (KAI-84). The crash one is a genuine FP. Logged KAI-70.

**anaru.terangi** 14:47  
+1 on racing tips = full opt-out. Please don’t train the model to be “helpful” by scoping to one newsletter. The Act does not let us be clever there.

**tomasz.kowalski** 14:51  
raising threshold to 0.90 in UAT this afternoon. will cost us more HITL volume — Fiona, your operators may see ~30% more reviews for a week. I’ll have a complaint-negative class in Sprint 7.

**fiona.walsh** 14:53  
30% more reviews is fine. a missed opt-out is not. thank you.  
also: the crash email still created a **tab in the spreadsheet**. Priya can we not dual-write until a human confirms? otherwise my champions start hunting a person who just has a bug.

**priya.nair** 14:56  
that’s a fair change. I’ll re-order KAI-24 so dual-write happens on CaseConfirmed, not on CaseCreated. Amelia / Sarah — that’s today if we can.

**amelia.brooks** 14:57  
can do. it’s a one-line move of the hook.  
:heart: 3

**james.mackenzie** 15:02  
logged as ISS-08. I’ll put the threshold change in the weekly RAG.

---

## 3. `#ai-coe` — n8n vs custom workers, 16 Jul 2026 11:05 (decision thread, still referenced)

**marcus.reid** 11:05  
Steering wants a recommendation on fabric before M1 closes tomorrow. Options I keep hearing: (a) n8n Enterprise self-hosted in Auckland, (b) Step Functions + lambdas, (c) a custom agent runtime Wei has been prototyping. Prefer not to relitigate in the room.

**wei.chen** 11:12  
(c) is a science project. I can demo it. I should not ship the Privacy Act clock on it.  
(b) we already operate, but every new BU is a PR and Rajesh becomes the bottleneck for 15 systems.  
(a) n8n: champions can *see* the workflow, we still version it in git, it stays in-VPC. Partnerships RPA is a later node, not a new platform.

**rajesh.patel** 11:14  
I have shipped n8n for the newsroom newsletter ops. I can have a skeleton that speaks DELETED/CROSSED/NA in a sprint. Step Functions I can also do. I cannot do both.

**priya.nair** 11:18  
Privacy Office will not debug JSON in a Lambda. If the champion has to take over a failed BU, they need a picture. n8n wins on operability. I’ll wear the licence conversation.

**marcus.reid** 11:22  
OK. n8n Enterprise, Auckland, git-backed. Wei you own the agent contract so we don’t end up with 15 snowflake canvases. I’ll find the licence in the CoE umbrella — flag me if it’s not inside the 35k licences line.  
Logged as DEC-01.  
:rocket: 6

---

## 4. `#kaitiaki-dev` — Adobe timeout, 4 Sep 2026 16:33

**mei.lin** 16:33  
@rajesh.patel the dry-run against nzVideo Adobe just sat on the spinner for a minute and died. 2.1 million profiles. we do **not** want a full resource walk. there is an email-indexed query — I’ll DM you the doc. this cannot go to UAT as-is.

**rajesh.patel** 16:36  
seen. BUG-19. I was using the generic Campaign “profiles” resource. will switch to the keyed lookup. sorry — that’s on me, I didn’t ask you first.

**wei.chen** 16:38  
please also cap worker time at 30s and return ERROR not hang. orchestrator will retry. I don’t want Sprint 7 demo looking like Phase 3 chasing.

**hannah.kim** 16:40  
I’ll keep Adobe off the UAT board until keyed lookup is green in dry-run. Helen is enough drama for one sprint.  
:sweat_smile: 4

---

## 5. `#kaitiaki-privacy-office` — 30-day clock reminder, 5 Sep 2026 08:04

**fiona.walsh** 08:04  
Manual process still running in parallel. This week we have **one** request at day 22 (spreadsheet, not Kaitiaki). Champion on leave in Partnerships. This is exactly the failure mode we funded this project to kill.  
I need Phase 3 elimination (KAI-22) not to slip behind M3. If Beta is only 6 BUs, the other 9 still need a nudge bot on the old thread.

**priya.nair** 08:11  
agreed. I’ll split KAI-22: (a) nudge on the **old** master thread for BUs not yet on n8n — we can do that Sprint 8; (b) native orchestrator timers for onboarded BUs — Sprint 9. That way we don’t wait for Partnerships RPA to stop missing 30 days.

**james.mackenzie** 08:14  
I’ll re-cut the Sprint 8 board. Fiona, the day-22 case — want Daniel to shadow it for the evidence pack, or leave it purely manual?

**fiona.walsh** 08:16  
Shadow. And if Kaitiaki would have caught it faster I want that in the steering slide, not a footnote.  
:this: 5
