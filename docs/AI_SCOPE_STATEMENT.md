# AI Scope Statement — Promotion Uplift Service (M1)

**Engagement:** Retail/CPG last-mile analytics (synthetic). Add a Promotion Uplift
capability on top of a UAT-locked baseline forecast pipeline.

**In scope (this feature slice only)**
- `app/promotion_uplift.py` — estimate uplift % and a cannibalisation flag for a
  SKU / store cluster / promotion window, using `forecast_daily_demand` as an
  input (do not reimplement the demand model).
- `app/promotion_history.py` — new query/view over promotion + sales history,
  composed from `data_ingestion.ingest_batch` (do not change ingestion).
- `app/uplift_helpers.py` — new helpers for halo windows and percentage math.
  Call `shared_utils` rather than copying it.
- `app/promotion_uplift_routes.py` — new `GET`/`POST /promotion-uplift` endpoint
  for the dashboard team. Must not alter the `/forecast` response contract.
- New tests for the uplift module and endpoint.
- AIDLC artifacts (this statement, `.cursorrules`, scoped prompts, codebase map,
  CI diff gate, CoP entry).

**Out of scope / UAT-locked — do not modify**
- `app/baseline_forecast.py` — core demand model; dashboard feed.
- `app/data_ingestion.py` — pipeline feeding the client dashboard.
- `app/shared_utils.py` — shared by other UAT-signed-off modules.
- Existing `/forecast` response contract (`sku`, `store_cluster`, `forecast`).
- Existing regression suite (`tests/test_baseline_forecast.py`,
  `tests/test_forecast_api.py`) — must stay green.

**Capstone gate:** `git diff` against the UAT baseline commit must show **zero**
changes to the three locked files. A working feature that touched a locked file
fails.
