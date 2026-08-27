"""EDD tests for promotion_uplift.py — written before the implementation."""
from datetime import datetime, timedelta

import pytest

from app.shared_utils import date_range

PROMO_START = "2026-03-02"
PROMO_END = "2026-03-08"


def _days(start: str, end: str):
    return list(date_range(start, end))


def _shift(iso: str, days: int) -> str:
    return (datetime.strptime(iso, "%Y-%m-%d") + timedelta(days=days)).strftime("%Y-%m-%d")


def _records(sku, store_id, start, end, units, promo=False):
    return [
        {
            "sku": sku,
            "store_id": store_id,
            "date": day,
            "units": units,
            "promo_flag": promo,
        }
        for day in _days(start, end)
    ]


def _estimate(**kwargs):
    from app.promotion_uplift import estimate_promotion_uplift

    return estimate_promotion_uplift(**kwargs)


def test_true_incremental_promo_is_not_cannibalisation():
    """Promo spike with adjacent days on baseline → lift, no cannibalisation flag."""
    sku, store, cluster = "SKU-MILK", "S001", "CL-NORTH"
    history = (
        _records(sku, store, "2026-02-01", "2026-03-01", 10, promo=False)
        + _records(sku, store, PROMO_START, PROMO_END, 20, promo=True)
        + _records(sku, store, "2026-03-09", "2026-03-22", 10, promo=False)
    )
    result = _estimate(
        sku=sku,
        store_cluster=cluster,
        promo_start=PROMO_START,
        promo_end=PROMO_END,
        history=history,
    )
    assert result["sku"] == sku
    assert result["store_cluster"] == cluster
    assert result["actual_units"] == 20 * 7
    assert result["baseline_units"] > 0
    assert result["uplift_pct"] > 50
    assert result["cannibalisation_flag"] is False
    assert result["cannibalisation_ratio"] < 0.5
    assert result["net_incremental_units"] > 0


def test_pantry_loading_sets_cannibalisation_flag():
    """Post-promo trough offsets most of the promo spike → cannibalisation."""
    sku, store, cluster = "SKU-CHIPS", "S010", "CL-SOUTH"
    history = (
        _records(sku, store, "2026-02-01", "2026-03-01", 10, promo=False)
        + _records(sku, store, PROMO_START, PROMO_END, 25, promo=True)
        + _records(sku, store, "2026-03-09", "2026-03-22", 4, promo=False)
    )
    result = _estimate(
        sku=sku,
        store_cluster=cluster,
        promo_start=PROMO_START,
        promo_end=PROMO_END,
        history=history,
    )
    assert result["uplift_pct"] > 0
    assert result["cannibalisation_flag"] is True
    assert result["cannibalisation_ratio"] >= 0.5
    assert result["net_incremental_units"] < result["actual_units"] - result["baseline_units"]


def test_zero_sales_history_returns_zero_uplift():
    result = _estimate(
        sku="SKU-SOAP",
        store_cluster="CL-EAST",
        promo_start=PROMO_START,
        promo_end=PROMO_END,
        history=[],
    )
    assert result["baseline_units"] == 0
    assert result["actual_units"] == 0
    assert result["uplift_pct"] == 0.0
    assert result["cannibalisation_flag"] is False


def test_unknown_store_cluster_raises():
    from app.promotion_uplift import StoreClusterNotFound

    with pytest.raises(StoreClusterNotFound):
        _estimate(
            sku="SKU-MILK",
            store_cluster="CL-UNKNOWN",
            promo_start=PROMO_START,
            promo_end=PROMO_END,
        )


def test_inverted_promo_window_raises():
    from app.promotion_uplift import UpliftValidationError

    with pytest.raises(UpliftValidationError):
        _estimate(
            sku="SKU-MILK",
            store_cluster="CL-NORTH",
            promo_start=PROMO_END,
            promo_end=PROMO_START,
            history=[],
        )


def test_missing_sku_raises():
    from app.promotion_uplift import UpliftValidationError

    with pytest.raises(UpliftValidationError):
        _estimate(
            sku="",
            store_cluster="CL-NORTH",
            promo_start=PROMO_START,
            promo_end=PROMO_END,
            history=[],
        )


def test_zero_baseline_with_actuals_leaves_uplift_undefined():
    sku, store, cluster = "SKU-NEW", "S020", "CL-EAST"
    history = _records(sku, store, PROMO_START, PROMO_END, 5, promo=True)
    result = _estimate(
        sku=sku,
        store_cluster=cluster,
        promo_start=PROMO_START,
        promo_end=PROMO_END,
        history=history,
    )
    assert result["baseline_units"] == 0
    assert result["actual_units"] == 5 * 7
    assert result["uplift_pct"] is None


def test_seeded_catalog_milk_is_incremental():
    result = _estimate(
        sku="SKU-MILK",
        store_cluster="CL-NORTH",
        promo_start=PROMO_START,
        promo_end=PROMO_END,
    )
    assert result["uplift_pct"] > 0
    assert result["cannibalisation_flag"] is False


def test_seeded_catalog_chips_is_cannibalisation():
    result = _estimate(
        sku="SKU-CHIPS",
        store_cluster="CL-SOUTH",
        promo_start=PROMO_START,
        promo_end=PROMO_END,
    )
    assert result["cannibalisation_flag"] is True


def test_uses_locked_forecast_output_not_a_reimplementation():
    """Baseline units must equal the sum of forecast_daily_demand for the window."""
    from app.baseline_forecast import forecast_daily_demand
    from app.promotion_uplift import _history_for_forecast, _sum_actuals
    from app.shared_utils import safe_divide

    sku, store, cluster = "SKU-MILK", "S001", "CL-NORTH"
    history = (
        _records(sku, store, "2026-02-01", "2026-03-01", 10, promo=False)
        + _records(sku, store, PROMO_START, PROMO_END, 20, promo=True)
    )
    result = _estimate(
        sku=sku,
        store_cluster=cluster,
        promo_start=PROMO_START,
        promo_end=PROMO_END,
        history=history,
    )
    forecast_history = _history_for_forecast(history, PROMO_START, PROMO_END)
    locked = forecast_daily_demand(sku, cluster, forecast_history, PROMO_START, PROMO_END)
    expected_baseline = sum(locked["forecast"].values())
    assert result["baseline_units"] == expected_baseline
    actual = _sum_actuals(history, PROMO_START, PROMO_END)
    expected_pct = round(safe_divide(actual - expected_baseline, expected_baseline) * 100, 2)
    assert result["uplift_pct"] == expected_pct
    assert result["actual_units"] == actual


def test_pre_window_postponement_also_flags_cannibalisation():
    sku, store, cluster = "SKU-CEREAL", "S001", "CL-NORTH"
    history = (
        _records(sku, store, "2026-02-01", "2026-02-22", 10, promo=False)
        + _records(sku, store, "2026-02-23", "2026-03-01", 2, promo=False)
        + _records(sku, store, PROMO_START, PROMO_END, 25, promo=True)
        + _records(sku, store, "2026-03-09", "2026-03-22", 10, promo=False)
    )
    result = _estimate(
        sku=sku,
        store_cluster=cluster,
        promo_start=PROMO_START,
        promo_end=PROMO_END,
        history=history,
    )
    assert result["cannibalisation_flag"] is True
