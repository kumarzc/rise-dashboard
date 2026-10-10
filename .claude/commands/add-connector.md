---
description: Add a new project/data source to RISE (adapter + config + test)
argument-hint: <project id> <adapter name> <folder>
---
Add a project from $ARGUMENTS. 1) If its layout matches `blueprint`, only add an entry to `config/projects.yaml`. Otherwise copy the closest adapter in `rise/adapters/` to `<adapter>.py`
and implement `build(project_id, code, name, folder) -> Bundle` following the contract in `rise/common.py` (sprints table with the 20 metric columns where measurable, `label_rag`, evidence per metric,
sources, docs for RAG, notes for every gap or proxy). 2) Use baseline-calibrated thresholds (`calibrate_thresholds`) for metrics with no SLA. 3) Add a test, run `python -m rise.pipeline` and `python -m pytest -q`,
and show the new project's latest scorecard. Never fabricate a metric the data cannot support.
