import logging

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import Engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import QueuePool

from app.core.config import Settings
from app.main import create_app
from tests.db_support import guarded_test_settings


def test_unconfigured_readiness(client: TestClient) -> None:
    assert client.get("/api/ready").status_code == 503
    assert client.get("/api/ready").json() == {"status": "unavailable"}
    assert client.get("/api/health").json() == {"status": "ok"}
    schema = client.get("/openapi.json").json()
    assert "503" in schema["paths"]["/api/ready"]["get"]["responses"]


def test_unreachable_database_preserves_process_health() -> None:
    # Port zero cannot identify a running PostgreSQL server; no service is stopped.
    settings = Settings(
        database_url=SecretStr("postgresql+psycopg://unused:placeholder@127.0.0.1:0/db")
    )
    with TestClient(create_app(settings)) as client:
        assert client.get("/api/health").status_code == 200
        assert client.get("/api/ready").status_code == 503


def test_readiness_logs_only_error_category(
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Acquisition/checkout failures must be caught as well as SELECT failures.
    def unavailable() -> Session:
        raise OperationalError("sensitive statement", {}, Exception("sensitive detail"))

    app = create_app()
    with TestClient(app) as client:
        monkeypatch.setattr(app.state, "session_factory", unavailable)
        with caplog.at_level(logging.WARNING):
            response = client.get("/api/ready")
    assert response.status_code == 503
    assert "OperationalError" in caplog.text
    assert "sensitive" not in caplog.text + response.text


@pytest.mark.postgres
def test_postgres_readiness_and_shutdown(pg_engine: Engine) -> None:
    settings = guarded_test_settings(
        pg_engine.url.render_as_string(hide_password=False)
    )
    app = create_app(settings)
    with TestClient(app) as client:
        assert client.get("/api/ready").json() == {"status": "ready"}
        assert client.get("/api/ready").status_code == 200
        assert client.get("/api/health").json() == {"status": "ok"}
        factory: sessionmaker[Session] = app.state.session_factory
        pool = factory.kw["bind"].pool
        assert isinstance(pool, QueuePool)
        assert pool.checkedout() == 0
    assert app.state.session_factory is None


@pytest.mark.postgres
def test_rejected_credentials_preserve_health(pg_engine: Engine) -> None:
    url = pg_engine.url.set(password="deliberately-invalid-test-value")
    settings = guarded_test_settings(url.render_as_string(hide_password=False))
    with TestClient(create_app(settings)) as client:
        assert client.get("/api/health").status_code == 200
        assert client.get("/api/ready").status_code == 503


@pytest.mark.postgres
def test_readiness_recovers_after_pool_exhaustion(pg_engine: Engine) -> None:
    settings = guarded_test_settings(
        pg_engine.url.render_as_string(hide_password=False)
    )
    app = create_app(settings)
    with TestClient(app) as client:
        factory: sessionmaker[Session] = app.state.session_factory
        engine = factory.kw["bind"]
        connections = [engine.connect() for _ in range(5)]
        try:
            assert client.get("/api/ready").status_code == 503
            assert client.get("/api/health").status_code == 200
        finally:
            for connection in connections:
                connection.close()
        assert client.get("/api/ready").status_code == 200
