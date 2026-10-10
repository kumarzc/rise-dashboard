---
description: Explain a project's current risk in plain language, with evidence
argument-hint: <project id, e.g. P4> [sprint number]
---
Read `data/store/rise.db` (tables scorecard, metric_state, recommendations, model_drivers) for project and sprint in $ARGUMENTS (default: latest sprint).
Write a one-page briefing for a steering committee: overall health and risk %, the 2-3 aspects driving it, the evidence (metric value vs threshold, trend, record-level rows),
what the PMO's own label says, and the top 3 mitigation actions with owner and expected gain. State what data is missing for that project. Do not invent numbers: quote the database.
