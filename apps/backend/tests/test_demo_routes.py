"""Demo endpoint shape tests."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app


def test_demo_overview_shape(db_url):
    with TestClient(create_app()) as c:
        r = c.get("/api/v1/demo/overview")
        assert r.status_code == 200
        body = r.json()
        assert "documents" in body
        assert "total_documents" in body
        assert "total_chunks" in body


def test_demo_questions_shape():
    with TestClient(create_app()) as c:
        r = c.get("/api/v1/demo/questions")
        assert r.status_code == 200
        qs = r.json()["questions"]
        assert len(qs) >= 3
        for q in qs:
            assert "document" in q and "question" in q