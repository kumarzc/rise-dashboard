---
description: Review and adjust metric thresholds or dimension weights safely
argument-hint: <metric_id or dimension> <what to change and why>
---
Apply the change in $ARGUMENTS in `config/make_catalog.py` (metrics) or `config/dimension_weights.csv`, regenerate, rerun the pipeline, and compare before/after: health score per project at the latest sprint,
how often each project's health RAG agrees with its PMO label, and the validation AUC. Keep the change only if the agreement or AUC does not get worse, otherwise explain the trade-off.
