# Email thread — Salesforce wrong-BU suppress and the Beta write window

**Subject (thread):** [Kaitiaki] UAT incident: suppression applied to Commercial BU — write freeze and Beta date  
**Classification:** Internal — Privacy / Production-adjacent  
**Related:** KAI-71, ISS-04, ESC-03, BUG-02, C-02

---

### 1. From Helen Croft  
**From:** Helen Croft &lt;helen.croft@trident.co.nz&gt;  
**To:** Priya Nair; Rajesh Patel; Hannah Kim  
**Cc:** Fiona Walsh; Grant Holloway; James MacKenzie; Wei Chen  
**Date:** Tuesday 1 September 2026, 17:09 NZST  
**Subject:** UAT incident: suppression applied to Commercial BU

Priya, Rajesh, Hannah —

I ran the first live (non dry-run) UAT case this afternoon against Salesforce Marketing Cloud for nzNews, using the test identity we agreed (`kaitiaki.uat+news@trident.co.nz`).

The run returned `CROSSED` with a timestamp, which looked correct in the n8n canvas. Ten minutes later Kiran Shah (Commercial) pinged me: that same email is now Do Not Contact on a **Commercial** lead record. It was never an nzNews subscriber.

I have asked Kiran to reverse the flag. Please treat the nzNews connector as **failed UAT**. I am not running another live write until:

1. you can show the Business Unit ID that will be mutated, in the console, before confirm, and  
2. Grant confirms we are allowed to write again this freeze.

I know we are all trying to get inside 30 days. Writing to the wrong BU is how we end up in front of Catherine.

Helen Croft  
Privacy Champion, nzNews

---

### 2. From Rajesh Patel  
**From:** Rajesh Patel &lt;rajesh.patel@trident.co.nz&gt;  
**To:** Helen Croft  
**Cc:** Priya Nair; Hannah Kim; Fiona Walsh; Grant Holloway; James MacKenzie; Wei Chen; Sarah O'Connor  
**Date:** Tuesday 1 September 2026, 18:22 NZST  
**Subject:** Re: UAT incident: suppression applied to Commercial BU

Helen —

Acknowledged, and sorry. You are right to stop.

What happened: the Salesforce sandbox notes Grant’s team sent us in August listed the Commercial BU ID first. The n8n node used that ID as a default. Dry-run (`KAI-42`) searches but does not assert that the record’s BU matches the champion’s BU, so it looked green. The live update then wrote DNC onto the Commercial lead.

Immediate actions (tonight / tomorrow):

- Connector flagged failed. JIRA **KAI-71** (Highest). No further live writes.
- Hard-code removed. BU ID will come from vault per-champion config, and the update payload will include an assertion that `record.businessUnitId == expected`.
- Hannah is rewriting the UAT script so a mismatch fails the test before Salesforce is called.
- Sarah will add the BU ID to the audit log line (KAI-61) so we can prove what we touched.

I will not ask you to re-test until Grant says the freeze allows it and you have seen the assertion in a dry-run recording.

Rajesh Patel  
Integration Engineer, AI CoE — Project Kaitiaki

---

### 3. From Grant Holloway  
**From:** Grant Holloway &lt;grant.holloway@trident.co.nz&gt;  
**To:** Rajesh Patel; Helen Croft  
**Cc:** Priya Nair; Fiona Walsh; James MacKenzie; Wei Chen; Marcus Reid; Kiran Shah  
**Date:** Wednesday 2 September 2026, 09:14 NZST  
**Subject:** Re: UAT incident: suppression applied to Commercial BU

Rajesh, Helen —

The Commercial org is in a **change freeze** through 19 September (end-of-quarter pipeline). Kiran reversing one DNC flag is already an exception I have to explain.

I cannot authorise another write from Kaitiaki into this Salesforce org before 22 September, even in the Marketing Cloud BU. The org is shared. Your “wrong BU” bug is exactly why the freeze exists.

If AI CoE needs a window earlier than that, it has to come from Marcus and Fiona to me in writing, with:

- the assertion Rajesh described, in a dry-run recording,  
- a named rollback owner on my team (Kiran),  
- a maximum of **one** test identity.

Until then the connector is read-only. I will not be available to debate this on Slack.

Grant Holloway  
CRM Platform Owner, Commercial Technology

---

### 4. From Fiona Walsh  
**From:** Fiona Walsh &lt;fiona.walsh@trident.co.nz&gt;  
**To:** Marcus Reid; Grant Holloway  
**Cc:** Priya Nair; James MacKenzie; Catherine Ng; Helen Croft; Wei Chen  
**Date:** Thursday 3 September 2026, 11:03 NZST  
**Subject:** Re: UAT incident: suppression applied to Commercial BU

Marcus, Grant —

I am escalating this as **ESC-03**.

Two clocks are now in conflict:

- Privacy Act 2020 — we still have a manual process that is brushing 30 days (one case is at day 22 this week, Partnerships champion on leave). Kaitiaki exists to end that.  
- Commercial freeze — through 19 September, with the first real UAT write now parked.

I do not want to bully a freeze. I also will not tell the Commissioner we paused a statutory control because of quarter-end pipeline.

Ask:

1. A **48-hour write window** in the week of 14 September, one test identity, Kiran on rollback, assertion in the payload — Grant’s own conditions.  
2. If that is refused, a written acceptance that M3 Beta on 9 October will include **6 of 15 BUs**, not 8, and that nzNews (our largest list) lands in Sprint 8/9. I need that on the steering slide, not as a surprise.

Catherine is copied because a wrong-BU suppress is a Privacy Act incident in miniature. Daniel Okonkwo is opening a file. It was a UAT identity, not a customer, and Kiran reversed it. I still want Legal’s view on whether we notify internally only.

Fiona Walsh  
Head of Privacy Office

---

### 5. From Marcus Reid  
**From:** Marcus Reid &lt;marcus.reid@trident.co.nz&gt;  
**To:** Fiona Walsh; Grant Holloway  
**Cc:** Priya Nair; James MacKenzie; Catherine Ng; Helen Croft; Wei Chen; Rajesh Patel  
**Date:** Friday 4 September 2026, 16:41 NZST  
**Subject:** Re: UAT incident: suppression applied to Commercial BU

Fiona, Grant —

Steering pack for 11 September will carry both options. My position, as budget owner:

- Kaitiaki **does not** write to the shared Salesforce org again until Rajesh’s assertion is in Review-green and Hannah has a recording. That bar is already met on paper; Rajesh says the PR lands Monday 7 Sep.  
- I am authorising contingency draw **C-02 NZD 6,000** for the hotfix and the extra Marketing Cloud seat so nzNews is no longer piggy-backing Commercial’s BU config.  
- Grant — I will call you Monday. I will ask for the 48-hour window in the week of 14 Sep, not a freeze cancellation. If you cannot give it, Fiona’s option 2 becomes the plan and we will not relitigate M3 in Slack.

Catherine — please treat this as internal-only unless you tell us otherwise. Test identity, reversed same day.

Priya, James: M3 success criteria to be restated as “nzNews **or** documented freeze exception + 8 other BUs” so we stop mixing the two.

Marcus Reid  
Head of AI Centre of Excellence
