# Multi-file diff review (M8)

Reviewed after implementation, before the feature commit.

**In scope (expected)**
- `app/promotion_uplift.py`
- `app/promotion_history.py`
- `app/uplift_helpers.py`
- `app/promotion_uplift_routes.py`
- `app/templates/uplift_demo.html`
- `tests/test_promotion_uplift.py`
- `tests/test_promotion_uplift_api.py`

**Out of scope — confirm untouched**
- `app/baseline_forecast.py`
- `app/data_ingestion.py`
- `app/shared_utils.py`
- `app/forecast_routes.py` (contract freeze; not in the three-file gate but
  left unchanged so `/forecast` cannot drift)

**Composer / agent overreach:** none. `create_app()` already self-registers a
new blueprint on `ImportError`-safe import, so `app/__init__.py` did not need
a follow-up edit for the endpoint.

If any locked file had appeared in `git diff`, it would have been reverted
before commit. The diff gate (`python scripts/diff_gate.py`) is the automated
check of the same rule.
