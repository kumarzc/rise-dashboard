# RISE - Risk Intelligence Signal Engine

Early-warning system for software projects (IIM Calcutta APAL capstone). Reads project data from five domains
(project, development, quality, resource, communication), scores health, predicts next-sprint Red risk, explains drivers and recommends evidence-backed mitigations.

## Layout
- `Project_Data/` raw data, one folder per project (never edit; adapters read it).
- `config/` `projects.yaml` (project -> adapter -> folder glob), `make_catalog.py` -> `metric_catalog.csv` (20 metrics, thresholds, weights), `dimension_weights.csv`, `playbook.yaml` (actions).
- `rise/adapters/` ONE adapter per source layout. Each returns a `Bundle` (see `rise/common.py`): master, sprints (one row per sprint, 20 metric columns + `label_rag`), evidence, sources, docs, notes.
- `rise/ingest.py` -> SQLite `data/store/rise.db`; `scoring.py` metric/dimension/overall health; `model.py` risk model; `agents.py` five domain agents + orchestrator;
  `knowledge.py` TF-IDF RAG (sprint-filtered); `recommend.py` playbook actions with evidence; `pipeline.py` runs everything; `app.py` Streamlit dashboard.
- `claude_commands/` slash commands (copy to `.claude/commands/`).
- `tests/` pytest. Run `python -m pytest -q` after every change.

## Commands
- `python -m rise.pipeline` rebuilds the store and all scores (about 15 s). `streamlit run app.py` starts the dashboard.
- After editing `config/make_catalog.py` run `python config/make_catalog.py`, then the pipeline.

## Rules
- Never fabricate data. A metric a project cannot supply stays NaN and gets a line in `Bundle.notes`; proxies are named in `Bundle.sources`.
- No hindsight: anything shown "as of sprint N" may only use data dated <= N (RAG retrieval and point-in-time metrics already do this).
- Displayed risk is out-of-fold (leave-one-project-out). Do not report in-sample accuracy.
- Model coefficients are constrained non-negative so more shortfall can never lower risk. Keep it explainable.
- Scales differ by project: use SLA overrides or `calibrate_thresholds` rather than loosening global defaults.
- Keep tests green; add a test with every new metric or adapter.
