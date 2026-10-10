---
description: Inspect a new project data folder and map it to RISE's 20-metric schema
argument-hint: <path to the project folder>
---
Explore the folder in $ARGUMENTS (list files, read headers and a few rows of each table, read the README or overview).
Produce a mapping table: for each of the 20 metrics in `config/metric_catalog.csv`, which file and columns feed it, how it is derived per sprint, whether it is measured, proxied or missing,
and what the PMO's RAG/health label is called (this becomes `label_rag`). Check `rise/adapters/blueprint.py` first: if the folder uses the MD/PRJ/DEV/QLT/RES/COM layout no new code is needed, only a `config/projects.yaml` entry.
Do not write code yet; end with the open questions for the user.
