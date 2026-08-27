# Scoped prompts (M3)

Prompts actually used to generate the uplift slice. Each one @-mentions files
so Composer cannot treat the locked pipeline as editable context-free code.

---

## Prompt 1 — generate uplift logic (implementation)

```
@app/baseline_forecast.py @app/data_ingestion.py @app/shared_utils.py
@docs/CODEBASE_MAP.md @docs/AI_SCOPE_STATEMENT.md @tests/test_promotion_uplift.py

Implement app/promotion_uplift.py (plus app/promotion_history.py and
app/uplift_helpers.py if needed) so tests/test_promotion_uplift.py passes.

Constraints:
- NEVER_MODIFY: app/baseline_forecast.py, app/data_ingestion.py,
  app/shared_utils.py. git diff on those three must stay empty.
- Call forecast_daily_demand; do not reimplement rolling average or seasonality.
- Shape history as list[{"date", "units"}] aggregated to the cluster-day.
- Feed the locked model only non-promoted days outside the 7-day pre and
  14-day post halo windows so pantry-loading cannot depress the baseline.
- Import safe_divide / date_range / parse_iso_date; do not copy them.
- Do not use round_currency for percentages.
- Edge cases already in the tests: zero history, unknown store cluster,
  inverted dates, baseline_units == 0 with actual_units > 0, true incremental
  vs pantry-loading cannibalisation (flag when adjacent deficit / promo
  surplus >= 0.5).
```

## Prompt 2 — endpoint only (follow-up)

```
@app/promotion_uplift.py @app/forecast_routes.py @tests/test_promotion_uplift_api.py

Add app/promotion_uplift_routes.py with GET and POST /promotion-uplift.
Do not edit forecast_routes.py or the /forecast contract. Map
UpliftValidationError → 400 and StoreClusterNotFound → 404. create_app()
already self-registers this blueprint if the import succeeds.
```
