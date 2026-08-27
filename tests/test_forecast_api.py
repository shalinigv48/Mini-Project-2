"""Regression tests for the UAT-locked /forecast response contract."""
from app import create_app


def test_health():
    client = create_app().test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_forecast_contract_shape():
    client = create_app().test_client()
    response = client.post(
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
    body = response.get_json()
    assert set(body.keys()) == {"sku", "store_cluster", "forecast"}
    assert body["sku"] == "SKU1"
    assert body["store_cluster"] == "CL1"
    assert "2026-01-05" in body["forecast"]
    assert isinstance(body["forecast"]["2026-01-05"], (int, float))


def test_forecast_missing_fields():
    client = create_app().test_client()
    response = client.post("/forecast", json={"sku": "SKU1"})
    assert response.status_code == 400
    assert "Missing required fields" in response.get_json()["error"]
