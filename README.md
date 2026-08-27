# Promotion Uplift Service — Capstone (Tredence / U-Next Cursor Track)

Synthetic Retail/CPG last-mile slice: estimate SKU-level promotion uplift and
flag cannibalisation **without** modifying the UAT-locked forecast pipeline.

## UAT-locked (do not modify)

- `app/baseline_forecast.py`
- `app/data_ingestion.py`
- `app/shared_utils.py`

## Run

```
py -m pip install -r requirements.txt
py -m pytest tests/
py -m app
```

- Demo UI: http://127.0.0.1:5000/promotion-uplift/demo
- `GET /promotion-uplift?sku=SKU-MILK&store_cluster=CL-NORTH&promo_start=2026-03-02&promo_end=2026-03-08`
- `POST /forecast` — existing dashboard contract (unchanged)

## CI (M11)

```
py scripts/run_ci.py
```

Pipeline: **lint → unit tests (coverage ≥ 80% on promotion_uplift) → regression → diff gate**.

## AIDLC artifacts

| Module | Artifact |
|---|---|
| M1 | `docs/AI_SCOPE_STATEMENT.md` |
| M2 | `.cursorrules` (`NEVER_MODIFY`) |
| M3 | `docs/SCOPED_PROMPTS.md` |
| M4 | `docs/CODEBASE_MAP.md` |
| M5–M6 | `app/promotion_uplift.py` + `docs/QUALITY_CHECKLIST.md` |
| M7 | `tests/test_promotion_uplift.py` |
| M8 | `docs/M8_DIFF_REVIEW.md` |
| M1b | `.cursor/skills/add-analytics-module-on-locked-pipeline/SKILL.md` |
| M10 | git log: tests commit before implementation commit |
| M11 | `.github/workflows/ci.yml` + `scripts/run_ci.py` |
| M12 | `docs/COP_ENTRY.md` |
