---
name: add-analytics-module-on-locked-pipeline
description: >-
  Adds a new analytics module on top of a UAT-locked forecast/ingestion
  pipeline without editing locked files. Use when introducing a new last-mile
  metric, endpoint, or view beside baseline_forecast.py, data_ingestion.py, or
  shared_utils.py, or when the user mentions UAT-locked files, NEVER_MODIFY,
  promotion uplift, or AIDLC capstone gates.
---

# Add an analytics module on a locked pipeline

## Goal

Ship a new capability that **reads** locked forecast/ingestion output. A working
feature that touched a locked file fails the gate.

## Checklist

1. Name the new module in an AI Scope Statement. List every UAT-locked path.
2. Confirm `.cursorrules` `NEVER_MODIFY` includes those paths.
3. Read the locked output contract (`@file`) and write a one-paragraph codebase
   map **before** generating code.
4. Write failing tests first (EDD). Commit tests before implementation.
5. Generate the new module with an `@`-scoped prompt. Call locked functions;
   do not copy `shared_utils` helpers.
6. Put new HTTP routes in a **new** file. Do not change existing response
   contracts.
7. `git diff` the locked files — must be empty. Run lint, new tests (coverage
   ≥ 80% on the new module), and the existing regression suite.
8. Log one decision or near-miss in the CoP doc.

## Do not

- Edit `app/baseline_forecast.py`, `app/data_ingestion.py`, `app/shared_utils.py`
- Reimplement rolling-average / seasonality already in the forecast module
- Copy `safe_divide` / `date_range` / `parse_iso_date` into a new file
- Reuse `round_currency` for percentages

## Layout for this repo

- Logic: `app/<feature>.py`
- Data view: `app/<feature>_history.py` calling `ingest_batch`
- Helpers: `app/<feature>_helpers.py`
- Routes: `app/<feature>_routes.py` (self-registered from `create_app`)
- Tests: `tests/test_<feature>.py`
