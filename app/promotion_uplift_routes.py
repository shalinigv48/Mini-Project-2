"""Dashboard-facing Promotion Uplift endpoint. New file — do not edit forecast_routes.py."""
from flask import Blueprint, jsonify, render_template, request

from app.promotion_uplift import (
    StoreClusterNotFound,
    UpliftValidationError,
    estimate_promotion_uplift,
)

bp = Blueprint("promotion_uplift", __name__)


def _payload_from_request():
    if request.method == "GET":
        return {
            "sku": request.args.get("sku"),
            "store_cluster": request.args.get("store_cluster"),
            "promo_start": request.args.get("promo_start"),
            "promo_end": request.args.get("promo_end"),
        }
    return request.get_json(silent=True) or {}


@bp.get("/promotion-uplift/demo")
def demo():
    return render_template("uplift_demo.html")


@bp.route("/promotion-uplift", methods=["GET", "POST"])
def promotion_uplift():
    payload = _payload_from_request()
    required = ("sku", "store_cluster", "promo_start", "promo_end")
    missing = [field for field in required if not payload.get(field)]
    if missing:
        return jsonify({"error": f"Missing required fields: {missing}"}), 400
    try:
        result = estimate_promotion_uplift(
            sku=payload["sku"],
            store_cluster=payload["store_cluster"],
            promo_start=payload["promo_start"],
            promo_end=payload["promo_end"],
        )
    except UpliftValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    except StoreClusterNotFound as exc:
        return jsonify({"error": f"Unknown store cluster: {exc}"}), 404
    return jsonify(result)
