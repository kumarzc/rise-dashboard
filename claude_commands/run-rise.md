---
description: Rebuild RISE end to end, run the tests and summarise what changed
---
Run `python -m rise.pipeline` and `python -m pytest -q` from the repo root. Report: any test failures (fix them), the validation line the pipeline prints,
and for each project the latest health score, RAG and risk %. Flag anything that looks wrong (a project with no score, a Red label with high health, NaN-only dimensions).
