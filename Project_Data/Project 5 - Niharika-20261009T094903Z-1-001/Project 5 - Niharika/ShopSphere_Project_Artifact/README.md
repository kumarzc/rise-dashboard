# ShopSphere synthetic project dataset (PRJ-SS01)

A synthetic project built to be internally consistent, as a companion to the team's LendFlow `Project_Artifact` dataset. It uses the same file codes and column names, and includes only the core subset of files needed for project-health scoring (40 CSVs).

- **Project:** ShopSphere, an omnichannel e-commerce replatforming for Harbourline Home & Living plc (a fictional UK retailer)
- **Timeline:** 5 Jan 2026 to 19 Jun 2026, 12 sprints of 2 weeks each (fixed time-boxes)
- **Team:** 12 people at start, delivered from Pune. There is one non-regretted resignation (EMP-206), backfilled by EMP-212 with a 2-week overlap. The UX designer rolls off as planned on 24 Apr.
- **Releases:**
  - REL-01 MVP on 27 Feb (on time)
  - REL-02 Checkout & Payments on 29 Apr (5 days late)
  - REL-03 GA on 19 Jun (on time)
- **Health profile:** mostly Green. SPR-04 and SPR-08 are Amber, and there are no Red sprints. The labels are in `MD-07.health` and `PRJ-17.assessed_health`. These columns are the **target**; do not use them as model features.

## Consistency rules enforced (fixes for the LendFlow conflicts)
1. No activity happens outside a person's `join_date`..`exit_date` (MD-04).
2. PRJ-02 `committed_story_ids` is the single source of truth. The committed count and points both derive from it, and `completed_points` matches the Done items in MD-09.
3. There is one capacity definition. `available_hrs` means net hours in both RES-03 and RES-04. PRJ-02 capacity equals the sum of `available_hrs × focus_factor`.
4. Costs are derived rather than hard-coded. Actual cost is paid working days × MD-05 cost rate, plus overtime. `variance_pct` in PRJ-11 is monthly. EAC is a true estimate at completion.
5. There is one health vocabulary (Green/Amber/Red). Every label is reproducible from the scorecard (`ShopSphere_Project_Health_Scorecard.xlsx`).
6. Defect density is expressed per 100 completed story points. Leakage is attributed to the origin release. No production defect appears before the first go-live. UAT sign-off happens on or before go-live.
7. Weekly reports cite only risks that are open on the report date.

See `00_Metadata/MD-21_Data_Dictionary.csv` for column definitions and `MD-20` for the scenario events. The scorecard workbook contains the health calculation, the LendFlow conflict log and 33 automated consistency checks (all pass).
