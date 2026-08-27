"""Promotion Uplift Service.

Given a SKU, store cluster, and promotion window, return estimated uplift %
and a cannibalisation flag. Baseline demand comes from the UAT-locked
forecast_daily_demand output — this module does not reimplement the model.
"""
from app.baseline_forecast import forecast_daily_demand
from app.promotion_history import query_promotion_sales, store_ids_for_cluster
from app.shared_utils import date_range, parse_iso_date, safe_divide
from app.uplift_helpers import (
    CANNIBALISATION_RATIO_THRESHOLD,
    halo_windows,
    uplift_percent,
)


class UpliftValidationError(ValueError):
    """Caller sent an unusable SKU, cluster, or date window."""


class StoreClusterNotFound(LookupError):
    """store_cluster is not in the promotion-history cluster map."""


def _require_window(promo_start: str, promo_end: str):
    try:
        start = parse_iso_date(promo_start)
        end = parse_iso_date(promo_end)
    except (TypeError, ValueError) as exc:
        raise UpliftValidationError("promo_start and promo_end must be YYYY-MM-DD") from exc
    if start > end:
        raise UpliftValidationError("promo_start must be on or before promo_end")
    return promo_start, promo_end


def _filter_to_cluster(history: list, store_cluster: str) -> list:
    stores = store_ids_for_cluster(store_cluster)
    if stores is None:
        raise StoreClusterNotFound(store_cluster)
    if not history:
        return []
    if not any("store_id" in row for row in history):
        return history
    return [row for row in history if row.get("store_id") in stores]


def _filter_to_sku(history: list, sku: str) -> list:
    wanted = sku.strip().upper()
    matched = []
    for row in history:
        row_sku = row.get("sku")
        if row_sku is None or str(row_sku).strip().upper() == wanted:
            matched.append(row)
    return matched


def _sum_actuals(records: list, start: str, end: str) -> float:
    """Total units sold in [start, end] inclusive."""
    window = set(date_range(start, end))
    return float(sum(row["units"] for row in records if row["date"] in window))


def _history_for_forecast(records: list, promo_start: str, promo_end: str) -> list:
    """Cluster-day {date, units} series for the locked forecast model.

    Drops promoted days and both halo windows so pantry-loading / postponement
    cannot depress the rolling-average baseline (see CoP entry).
    """
    pre, post = halo_windows(promo_start, promo_end)
    excluded = set(date_range(promo_start, promo_end))
    excluded.update(date_range(pre[0], pre[1]))
    excluded.update(date_range(post[0], post[1]))
    by_date = {}
    for row in records:
        if row["date"] in excluded or row.get("promo_flag"):
            continue
        by_date[row["date"]] = by_date.get(row["date"], 0) + row["units"]
    return [{"date": day, "units": units} for day, units in sorted(by_date.items())]


def _baseline_units(sku: str, store_cluster: str, forecast_history: list, start: str, end: str) -> float:
    locked = forecast_daily_demand(sku, store_cluster, forecast_history, start, end)
    return float(sum(locked["forecast"].values()))


def estimate_promotion_uplift(
    sku: str,
    store_cluster: str,
    promo_start: str,
    promo_end: str,
    history: list | None = None,
) -> dict:
    """Estimate promo uplift % vs the locked baseline, plus cannibalisation.

    Args:
        sku: SKU identifier.
        store_cluster: store cluster identifier (must exist in the cluster map).
        promo_start: ISO start date of the promotion (inclusive).
        promo_end: ISO end date of the promotion (inclusive).
        history: optional pre-normalized sales rows. If omitted, rows are
            loaded from the promotion + sales history view.

    Returns:
        dict with baseline_units, actual_units, uplift_pct (None if undefined),
        cannibalisation_flag, cannibalisation_ratio, and net_incremental_units.
    """
    if not isinstance(sku, str) or not sku.strip():
        raise UpliftValidationError("sku is required")
    if not isinstance(store_cluster, str) or not store_cluster.strip():
        raise UpliftValidationError("store_cluster is required")
    promo_start, promo_end = _require_window(promo_start, promo_end)

    if history is None:
        loaded = query_promotion_sales(sku, store_cluster)
        if loaded is None:
            raise StoreClusterNotFound(store_cluster)
        records = loaded
    else:
        records = _filter_to_sku(_filter_to_cluster(history, store_cluster), sku)

    forecast_history = _history_for_forecast(records, promo_start, promo_end)
    baseline_units = _baseline_units(sku, store_cluster, forecast_history, promo_start, promo_end)
    actual_units = _sum_actuals(records, promo_start, promo_end)

    pre, post = halo_windows(promo_start, promo_end)
    pre_actual = _sum_actuals(records, pre[0], pre[1])
    post_actual = _sum_actuals(records, post[0], post[1])
    pre_baseline = _baseline_units(sku, store_cluster, forecast_history, pre[0], pre[1])
    post_baseline = _baseline_units(sku, store_cluster, forecast_history, post[0], post[1])

    surplus = max(0.0, actual_units - baseline_units)
    deficit = max(0.0, pre_baseline - pre_actual) + max(0.0, post_baseline - post_actual)
    ratio = safe_divide(deficit, surplus)
    cannibalisation_flag = surplus > 0 and ratio >= CANNIBALISATION_RATIO_THRESHOLD
    net_incremental_units = (actual_units - baseline_units) - deficit

    return {
        "sku": sku.strip().upper(),
        "store_cluster": store_cluster,
        "promo_start": promo_start,
        "promo_end": promo_end,
        "baseline_units": baseline_units,
        "actual_units": actual_units,
        "uplift_pct": uplift_percent(actual_units, baseline_units),
        "cannibalisation_flag": cannibalisation_flag,
        "cannibalisation_ratio": round(ratio, 4),
        "net_incremental_units": round(net_incremental_units, 1),
    }
