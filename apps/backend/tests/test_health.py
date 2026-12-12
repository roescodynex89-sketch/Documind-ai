"""Health endpoint tests."""
from __future__ import annotations


def test_health_returns_200(client):
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["version"]
    assert body["environment"] in {"development", "test", "production"}
    # DB may be up or down in unit test — field must exist
    assert body["database"] in {"ok", "unavailable"}


def test_openapi_available(client):
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    assert "openapi" in resp.json()