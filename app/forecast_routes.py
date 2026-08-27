"""UAT-signed-off /forecast endpoint. Response contract must not change."""
from flask import Blueprint, jsonify, request

from app.baseline_forecast import forecast_daily_demand

bp = Blueprint("forecast", __name__)


@bp.get("/health")
def health():
    return jsonify({"status": "ok"})


@bp.post("/forecast")
def forecast():
    """Return baseline daily demand for a SKU / store cluster / window.

    Request JSON: sku, store_cluster, start, end, optional history
    (list of {date, units}). Response: {sku, store_cluster, forecast}.
    """
    payload = request.get_json(silent=True) or {}
    required = ("sku", "store_cluster", "start", "end")
    missing = [field for field in required if field not in payload]
    if missing:
        return jsonify({"error": f"Missing required fields: {missing}"}), 400

    history = payload.get("history") or []
    result = forecast_daily_demand(
        payload["sku"],
        payload["store_cluster"],
        history,
        payload["start"],
        payload["end"],
    )
    return jsonify(result)
