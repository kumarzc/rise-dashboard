# RISE - Risk Intelligence Signal Engine

Early-warning system for software projects (IIM Calcutta APAL capstone). Reads project data from five domains
(project, development, quality, resource, communication), scores health, predicts next-sprint Red risk, explains drivers and recommends evidence-backed mitigations.

## Layout
- `Project_Data/` raw data, one folder per project (never edit; adapters read it).
- `config/` `projects.yaml` (project -> adapter -> folder glob), `make_catalog.py` -> `metric_catalog.csv` (20 metrics, thresholds, weights), `dimension_weights.csv`, `playbook.yaml` (actions).
- `rise/adapters/` ONE adapter per source layout. Each returns a `Bundle` (see `rise/common.py`): master, sprints (one row per sprint, 20 metric columns + `label_rag`), evidence, sources, docs, notes.
- `rise/ingest.py` -> SQLite `data/store/rise.db`; `scoring.py` metric/dimension/overall health; `model.py` risk model; `agents/` package: Validator, Data Processor, five Execution agents + orchestrator, Recommendation Engine;
  `knowledge.py` TF-IDF RAG (sprint-filtered); `config/playbook.yaml` actions carry fix_type and Short/Long term; `pipeline.py` runs everything; `app.py` Streamlit dashboard.
- `claude_commands/` slash commands (copy to `.claude/commands/`).
- `tests/` pytest. Run `python -m pytest -q` after every change.

## Commands
- `python -m rise.pipeline` rebuilds the store and all scores (about 15 s). `streamlit run app.py` starts the dashboard.
- After editing `config/make_catalog.py` run `python config/make_catalog.py`, then the pipeline.
- `python -m rise.weekly_report` writes the weekly email to `outbox/weekly/<date>.html`; it sends only if all `RISE_SMTP_*` env vars are set (recipients in `config/recipients.yaml`).

## Rules
- Never fabricate data. A metric a project cannot supply stays NaN and gets a line in `Bundle.notes`; proxies are named in `Bundle.sources`.
- No hindsight: anything shown "as of sprint N" may only use data dated <= N (RAG retrieval and point-in-time metrics already do this).
- Displayed risk is out-of-fold (leave-one-project-out). Do not report in-sample accuracy.
- Model coefficients are constrained non-negative so more shortfall can never lower risk. Keep it explainable.
- Scales differ by project: use SLA overrides or `calibrate_thresholds` rather than loosening global defaults.
- Keep tests green; add a test with every new metric or adapter.

## Agents and UI (current design)
- Pipeline: Validator Agent -> Data Processor Agent -> Execution agents (Project, Development, Quality, Resource, Communication) -> Recommendation Engine -> Streamlit output on Render. Full context: `rise-skill/SKILL.md` (copy to `.claude/skills/rise-skill/`).
- RAG bands: Green >= 90, Amber 70-90, Red < 70. Drill-down: portfolio meter -> project dimensions -> dimension issues with reasons, fix type, Short/Long term.

- Weekly history: `rise/weekly.py`, table `weekly_snapshots` (one row per project per ISO week; a rerun replaces only that week; `ingest.persist` never drops it). Week-on-week change is blank when the previous ISO week is missing. No action log exists, so never attribute a score change to an action.
- Refresh: `rise/refresh.py` (button in the UI, top right) re-runs the analysis for every folder in `Project_Data`, auto-discovering new blueprint-layout folders. UI rules: `riseui/SKILL.md` (copy to `.claude/skills/riseui/`).
