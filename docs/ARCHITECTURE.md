# RISE architecture

```
Project_Data/ (5 layouts)
   |  adapters (one per layout) -> Bundle: master, sprints[20 metrics + label], evidence, sources, docs, notes
   v
SQLite store  data/store/rise.db      raw__*, file_catalog, sprint_metrics, evidence, docs, metric_sources, data_notes
   |
   v  scoring.py     metric score 0-100 -> dimension score -> overall health (coverage-shrunk toward 70)
   v  model.py       25 features -> logistic (coef >= 0), leave-one-project-out; per-dimension risk models
   v  agents.py      5 domain agents (state, trend, driver share, evidence pointer) + orchestrator ranking
   v  knowledge.py   TF-IDF retrieval, filtered to documents dated <= selected sprint
   v  agents/recommender.py  issue reasons + playbook fixes (fix type, Short/Long term) + what-if gain + evidence + documents
   v
results tables: scorecard, metric_state, model_drivers, recommendations, model_*   ->  app.py
```

## Data contract (Bundle)
- `sprints`: one row per sprint with `sprint_id`, `start`, `end`, `label_rag` (PMO assessment), and any of the 20 metric columns (NaN if not measurable).
- `evidence[metric_id]`: record-level rows behind the metric (with `sprint_id` where possible).
- `sources[metric_id]`: how the metric was derived. `notes`: every proxy or gap. `docs`: narrative text with `sprint_id` for retrieval.

## Design decisions
- Target: next sprint labelled Red. Labels are shifted one sprint so the model predicts rather than describes.
- Point-in-time metrics (schedule variance, retrieval) so history views contain no hindsight.
- Imputed features take the dimension mean and are excluded from displayed drivers. Dimension scores with thin coverage are pulled toward a neutral 70.
- Thresholds: global defaults, MD-17 SLA overrides (P4, P5), baseline calibration where no SLA exists (P1, P2 defect density).
