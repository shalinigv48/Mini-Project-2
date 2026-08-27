"""EDD tests for GET/POST /promotion-uplift — written before the routes module."""
from app import create_app


def _client():
    return create_app().test_client()


def test_post_promotion_uplift_incremental():
    response = _client().post(
        "/promotion-uplift",
        json={
            "sku": "SKU-MILK",
            "store_cluster": "CL-NORTH",
            "promo_start": "2026-03-02",
            "promo_end": "2026-03-08",
        },
    )
    assert response.status_code == 200
    body = response.get_json()
    assert body["sku"] == "SKU-MILK"
    assert body["cannibalisation_flag"] is False
    assert body["uplift_pct"] > 0
    assert "baseline_units" in body
    assert "actual_units" in body


def test_get_promotion_uplift_cannibalisation():
    response = _client().get(
        "/promotion-uplift",
        query_string={
            "sku": "SKU-CHIPS",
            "store_cluster": "CL-SOUTH",
            "promo_start": "2026-03-02",
            "promo_end": "2026-03-08",
        },
    )
    assert response.status_code == 200
    assert response.get_json()["cannibalisation_flag"] is True


def test_unknown_cluster_is_404():
    response = _client().post(
        "/promotion-uplift",
        json={
            "sku": "SKU-MILK",
            "store_cluster": "CL-UNKNOWN",
            "promo_start": "2026-03-02",
            "promo_end": "2026-03-08",
        },
    )
    assert response.status_code == 404


def test_inverted_window_is_400():
    response = _client().post(
        "/promotion-uplift",
        json={
            "sku": "SKU-MILK",
            "store_cluster": "CL-NORTH",
            "promo_start": "2026-03-08",
            "promo_end": "2026-03-02",
        },
    )
    assert response.status_code == 400


def test_forecast_contract_untouched_after_uplift_route_exists():
    response = _client().post(
        "/forecast",
        json={
            "sku": "SKU1",
            "store_cluster": "CL1",
            "history": [{"date": "2026-01-01", "units": 10}],
            "start": "2026-01-05",
            "end": "2026-01-05",
        },
    )
    assert response.status_code == 200
    assert set(response.get_json().keys()) == {"sku", "store_cluster", "forecast"}
