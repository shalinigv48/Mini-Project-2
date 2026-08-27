"""Retail/CPG last-mile analytics service.

create_app() always registers the UAT-signed-off /forecast contract.
Optional later modules (promotion uplift) self-register if present so the
locked pipeline does not need to change when a new capability is added.
"""
from flask import Flask


def create_app():
    app = Flask(__name__)
    app.config["JSON_SORT_KEYS"] = False

    from app.forecast_routes import bp as forecast_bp
    app.register_blueprint(forecast_bp)

    try:
        from app.promotion_uplift_routes import bp as uplift_bp
        app.register_blueprint(uplift_bp)
    except ImportError:
        pass

    return app
