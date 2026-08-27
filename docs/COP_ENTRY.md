# CoP entry — Promotion Uplift capstone (M12)

**Context:** Adding SKU-level promo uplift on a UAT-locked baseline forecast.

**Decision:** Feed `forecast_daily_demand` only non-promoted days **outside**
the 7-day pre and 14-day post halo windows.

**Why it matters:** The locked model is a rolling average. If pantry-loading
troughs (or pre-promo postponement) stay in `history`, the baseline drops, raw
uplift looks healthier, and the adjacent deficit shrinks — cannibalisation
hides inside the model you were not allowed to change. Excluding halo days
keeps the signed-off model intact and still gives an honest lift vs
pull-forward split.

**Trade-off:** You need enough clean history *before* the halo (here, 1–22 Feb).
A brand-new SKU with only promo-week sales correctly returns `uplift_pct: null`
(undefined), not a fake 0% or a patched `safe_divide`.

**Near-miss:** Tempting to “fix” zero-baseline in `shared_utils.safe_divide` or
to reuse `round_currency` for percentages. Both would have failed the capstone
gate (locked file / wrong contract). Handle undefined lift and `%` rounding in
the new module instead.

**For a teammate:** Call the locked forecast; do not copy it. If the output looks
too good, check what you put in `history` before you reach for the model.
