"""Liveness and readiness are separate and never expose connection secrets."""

from fastapi.testclient import TestClient

from app.db import get_engine
from app.main import app

client = TestClient(app)


def test_readiness_requires_explicit_database(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    get_engine.cache_clear()
    response = client.get("/health/ready")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database not ready"}
    get_engine.cache_clear()


def test_readiness_accepts_queryable_database(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'ready.sqlite3'}")
    get_engine.cache_clear()
    response = client.get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "service": "invisible-revenue"}
    get_engine.cache_clear()


def test_readiness_does_not_leak_database_url(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE_URL", "broken-driver://hidden-user:secret-password@localhost/demo")
    get_engine.cache_clear()
    response = client.get("/health/ready")
    assert response.status_code == 503
    assert "secret-password" not in response.text
    get_engine.cache_clear()
