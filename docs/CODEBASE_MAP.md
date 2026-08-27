# Codebase map — baseline_forecast.py output contract (M4)

Written **before** any new module calls the forecast, from reading
`app/baseline_forecast.py` and `docs` equivalents in the signed-off pipeline.

`forecast_daily_demand(sku, store_cluster, history, start, end)` returns a dict
with three keys: `sku` and `store_cluster` echoed from the caller, and
`forecast` — a mapping of every ISO date in `[start, end]` inclusive to a
**float unit count** (one decimal). The unit count is a rolling-average base
rate from `history` (a list of `{"date": "YYYY-MM-DD", "units": int}` records;
empty history yields `0.0` for every day) multiplied by a weekday seasonality
factor. The promotion uplift service must treat this `forecast` mapping as the
baseline demand series for the promotion window (and for adjacent halo windows)
and must not recompute seasonality or the rolling average itself.

Downstream data flow: raw records → `data_ingestion.normalize_sales_record` /
`ingest_batch` (sku uppercased, `units_sold` → `units`, `promo_flag`) → history
shaped as `{date, units}` → `forecast_daily_demand` → `{date: units}` baseline.
