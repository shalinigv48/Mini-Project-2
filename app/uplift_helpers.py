"""Helpers for the promotion uplift feature.

New file — do not add these to shared_utils.py (UAT-locked). Date parsing,
date_range, and safe_divide are imported from shared_utils, not copied.
round_currency is intentionally not used: it is a currency contract.
"""
from datetime import timedelta

from app.shared_utils import parse_iso_date, safe_divide

PRE_HALO_DAYS = 7
POST_HALO_DAYS = 14
CANNIBALISATION_RATIO_THRESHOLD = 0.5


def shift_iso(iso_date: str, days: int) -> str:
    """Return YYYY-MM-DD shifted by `days` (may be negative)."""
    return (parse_iso_date(iso_date) + timedelta(days=days)).strftime("%Y-%m-%d")


def halo_windows(promo_start: str, promo_end: str):
    """Return ((pre_start, pre_end), (post_start, post_end)) halo bounds.

    Defaults match common CPG practice: 7 days pre (purchase postponement)
    and 14 days post (pantry-loading / forward-buy).
    """
    pre = (shift_iso(promo_start, -PRE_HALO_DAYS), shift_iso(promo_start, -1))
    post = (shift_iso(promo_end, 1), shift_iso(promo_end, POST_HALO_DAYS))
    return pre, post


def round_pct(value: float) -> float:
    """Round a percentage to 2 decimal places. Not round_currency."""
    return round(value, 2)


def uplift_percent(actual_units: float, baseline_units: float):
    """(actual - baseline) / baseline * 100, or None when baseline is 0 and actual > 0."""
    if baseline_units == 0:
        return None if actual_units > 0 else 0.0
    return round_pct(safe_divide(actual_units - baseline_units, baseline_units) * 100)
