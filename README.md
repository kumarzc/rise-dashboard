# RISE - Risk Intelligence Signal Engine

An early-warning system for software project management. RISE reads project data from five domains (project tools, development activity, quality, resources, communication), scores health, estimates the probability that the **next sprint turns Red**, explains the drivers with evidence, and recommends specific mitigations.

Capstone, IIM Calcutta - Advanced Program on AI for Leaders.

## What is in this repo

| Your layer | Where it lives |
|---|---|
| 1. Data ingestion (many formats, stored internally) | `rise/adapters/*`, `rise/ingest.py` -> SQLite `data/store/rise.db` (raw tables, file catalog, standardised metrics, evidence, documents) |
| 2. Normalising and processing (mapping, semantic alignment) | Adapters map every project to one **20-metric, 5-dimension schema** (`config/metric_catalog.csv`); `rise/scoring.py` turns metrics into 0-100 scores |
| 3a. Knowledge sources + RAG | `rise/knowledge.py`: TF-IDF retrieval over each project's narrative documents, restricted to what was knowable at the selected sprint |
| 3b. Execution engine, one agent per domain | `rise/agents.py`: Project, Development, Quality, Resource and Communication agents plus an orchestrator |
| 3c. Recommendation engine | `rise/recommend.py` + `config/playbook.yaml`: ranked actions with owner, effort, expected health gain, evidence rows and cited documents |
| 4. Scorecard | `app.py` (Streamlit): overall health, risk % per aspect, drivers, drill-through to records, mitigations, trends, model validation, data coverage |

Health score = weighted dimensions (Project 30%, Development 20%, Quality 20%, Resource 15%, Communication 15%). Each metric scores 100 at target, 60 at warning, 20 at critical, linear between. Green is 75 or above, Amber 55 or above, Red below 55.

The risk model is an L2 logistic regression with non-negative weights, over 20 metric shortfalls and 5 dimension trends. It is validated **leave-one-project-out**: every score on screen comes from a model that never saw that project.

## Run it (step by step)

1. Install Python 3.11 or newer.
2. Open a terminal in the code folder. `Project_Data` can stay one level up, in `RISE`; RISE finds it in either place:
   ```
   cd "C:\_KUMAR\Learning\IIM APAL\Capstone\RISE\RISE_Code"
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Build the store and all scores (about 15 seconds):
   ```
   python -m rise.pipeline
   ```
4. Run the tests: `python -m pytest -q` (all should pass).
5. Start the dashboard: `streamlit run app.py` (opens http://localhost:8501).

If a project folder is not found, check the `folder` glob for it in `config/projects.yaml`. Project folders were matched with `*` so the Google Drive timestamp suffix does not matter.

## Continue with Claude Code (step by step)

1. Install Claude Code and sign in (see the Claude Code docs), then in the `RISE_Code` folder run `claude`.
2. Install the slash commands once (they are shipped in `claude_commands/`): `xcopy claude_commands .claude\commands /E /I` (Windows) or `mkdir -p .claude && cp -r claude_commands .claude/commands`. Claude Code reads `CLAUDE.md` automatically: it knows the layout, the commands and the rules (no fabricated data, no hindsight, out-of-fold validation only).
3. First prompt: `/run-rise`. It rebuilds everything, runs the tests and summarises each project.
4. Brief a steering committee: `/explain-project P4 6` (project P4 as of sprint 6).
5. Bring in a new project:
   - `/map-data <folder>` produces the mapping table and open questions, with no code yet.
   - `/add-connector P6 blueprint "<folder>"` adds it (an entry in `config/projects.yaml` if the layout is the MD/PRJ/DEV/QLT/RES/COM blueprint, a new adapter otherwise) with a test.
6. Add a metric: `/add-metric <metric_id> <dimension> <direction>`. Tune thresholds or weights: `/tune-thresholds ...`, which compares before and after.
7. Work in small steps, always finish with `python -m pytest -q`, and commit when green.

Useful prompts to try:
- "Why did P4 go Red at sprint 6? Show the evidence trail and what RISE said one sprint earlier."
- "Add an LLM step that rewrites each recommendation as an executive summary, using only the stored evidence."
- "Add a CSV/Jira export connector so a live project can be uploaded in the app."

## Where things are configured

- Metrics, thresholds, weights: `config/make_catalog.py` (then `python config/make_catalog.py`); dimension weights: `config/dimension_weights.csv`.
- Mitigation playbook: `config/playbook.yaml`.
- Which project uses which adapter: `config/projects.yaml`.
- Thresholds per project: SLAs from the data where they exist (P4, P5 from MD-17), otherwise calibrated to the project's own first third of sprints (P1 and P2 defect density).

## What the data supports, and what it does not

- Every project is mapped to the same 20 metrics, but no project provides all of them. The **Data & coverage** page shows the matrix; gaps stay blank and proxies are labelled in the derivation notes. P3 (Kaitiaki) is thin: 7 sprints, several metrics available for the last sprint only.
- Sprint labels come from each project's own assessment (P1 risk label, P2 RAG status, P3 weekly overall RAG, P4 and P5 PRJ-17).
- Validation on this data: pooled out-of-fold AUC about 0.80 (the plain health score alone is about 0.82), 1 of 5 Red onsets flagged a sprint ahead, 12% false-alarm rate. P3 and P5 never turn Red, so AUC is pooled. With five projects, treat the percentages as directional; the system's value is the explained, evidence-backed ranking of drivers and actions, not a precise forecast. More projects will improve it, so keep adding them.
- Retrieval is TF-IDF, not an LLM. It is transparent and offline; an LLM step can be added on top of the stored evidence.

## Capstone demo script (10 minutes)

1. Portfolio: five projects, health and next-sprint risk, first action for each.
2. P4 LendFlow: move the "as of sprint" slider to 4, 5, 6. Show the risk climbing before the Red labels, then the drivers and drill-through to defect records.
3. Mitigations page: the top action with owner, expected gain, evidence rows and quoted documents.
4. Model and validation: be upfront about what it does and does not predict.
5. Data and coverage: show how five different layouts were normalised, and the gaps stated rather than faked.

## Host it on Render

1. `python -m rise.pipeline` then `python -m rise.export_deploy` (writes the slim `data/deploy/rise_app.db`, no raw project tables).
2. Put the code in its **own private GitHub repo** (the contents of `RISE_Code` only; `Project_Data` stays outside it).
3. In Render: New > Web Service (or Blueprint, using `render.yaml`), connect the repo, then:
   - Build command: `pip install -r requirements-deploy.txt`
   - Start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
   - Environment variables: `PYTHON_VERSION=3.12.7`, `RISE_PASSWORD=<your password>` (the dashboard then asks for it).
4. To refresh the data: rerun steps 1 and push the new `data/deploy/rise_app.db`; Render redeploys automatically.

## Agent pipeline and dashboard (v2)
Validator Agent (metadata checks; failed projects show "Information missing" on the dashboard) -> Data Processor Agent (mapping, alignment, normalisation) -> Execution agents per dimension -> Recommendation Engine (reasons, fix type, Short/Long term, evidence). Health meter RAG: Green >= 90, Amber 70-90, Red < 70. Click a project's "Drill down", then a dimension, to see issues and fixes. After pulling these changes run `py -m rise.pipeline`, `py -m rise.export_deploy`, then commit and push so Render redeploys. Context file for Claude Code: `rise-skill/SKILL.md`.

## Refreshing with new data
Put new or updated project folders in `Project_Data` and click **Refresh data** (top right of the dashboard) or run `py -m rise.refresh`. Folders in the artifact-blueprint layout (with `00_Metadata`) are discovered automatically; other layouts are listed as skipped. On Render, `Project_Data` must be committed inside the repo; refreshed results last until the service restarts, so commit a new `data/deploy/rise_app.db` (`py -m rise.pipeline`, `py -m rise.export_deploy`) to make them permanent.
