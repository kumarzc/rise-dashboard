---
description: Add a metric to RISE (catalog row, adapter derivations, playbook action, test)
argument-hint: <metric_id> <dimension> <direction higher|lower|band>
---
Add the metric in $ARGUMENTS. 1) Add a row in `config/make_catalog.py` (name, dimension, direction, target/warning/critical, unit, weight, definition, source) and run it.
2) Derive it in every adapter where the data supports it (leave NaN elsewhere and add a note). 3) Add an action under the metric id in `config/playbook.yaml` with keywords for retrieval.
4) Update the feature count wherever it is documented (features are generated from the catalog automatically). 5) Run pipeline and tests; report AUC before and after.
