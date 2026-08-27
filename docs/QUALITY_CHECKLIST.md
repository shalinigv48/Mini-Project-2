# Quality checklist — promotion_uplift.py (M5–M6)

- [x] Uses `forecast_daily_demand` output; does not reimplement seasonality.
- [x] Uses `data_ingestion.ingest_batch` via `promotion_history.py`.
- [x] Imports `safe_divide`, `date_range`, `parse_iso_date` from
      `shared_utils.py` — **not copied**.
- [x] Does **not** reuse `round_currency` for percentages (`round_pct` /
      `uplift_percent` live in `uplift_helpers.py`).
- [x] Edge cases: zero history, unknown cluster, inverted dates, missing SKU,
      baseline 0 with actuals > 0, incremental vs pantry-loading vs postponement.
- [x] New routes live in `promotion_uplift_routes.py`; `/forecast` contract
      unchanged.
- [x] flake8-clean; public functions documented.
