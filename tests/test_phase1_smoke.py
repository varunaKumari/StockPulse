"""Phase 1 smoke tests covering app startup, health endpoints, ORM metadata, and Alembic."""

from pathlib import Path

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect

import app.models  # noqa: F401
from app.core.database import Base
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.workers.celery_app import celery_app


def test_health_and_api_status(client: TestClient) -> None:
    """Verify liveness and API v1 status endpoints respond cleanly."""
    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    assert health_resp.json()["status"] == "ok"

    status_resp = client.get("/api/v1/status")
    assert status_resp.status_code == 200
    assert status_resp.json() == {"api_version": "v1", "status": "operational"}


def test_openapi_docs_available(client: TestClient) -> None:
    """Verify FastAPI Swagger UI and OpenAPI schema are accessible."""
    docs_resp = client.get("/docs")
    assert docs_resp.status_code == 200
    schema_resp = client.get("/openapi.json")
    assert schema_resp.status_code == 200
    assert schema_resp.json()["info"]["title"] == "StockPulse"


def test_all_expected_tables_registered_in_metadata() -> None:
    """Verify all required domain tables exist in SQLAlchemy Base.metadata."""
    expected_tables = {
        "users",
        "stocks",
        "portfolios",
        "portfolio_holdings",
        "transactions",
        "watchlists",
        "watchlist_stocks",
        "price_history",
        "price_alerts",
        "alert_logs",
        "portfolio_snapshots",
        "backtest_runs",
    }
    assert expected_tables.issubset(set(Base.metadata.tables.keys()))


def test_alembic_initial_migration_applies_and_downgrades(tmp_path: Path, monkeypatch) -> None:
    """Verify Alembic upgrade head and downgrade base run cleanly."""
    db_file = tmp_path / "alembic_test.db"
    db_url = f"sqlite:///{db_file}"
    monkeypatch.setenv("DATABASE_URL", db_url)

    from app.core.config import get_settings

    get_settings.cache_clear()
    try:
        alembic_cfg = Config("alembic.ini")
        alembic_cfg.set_main_option("sqlalchemy.url", db_url)

        command.upgrade(alembic_cfg, "head")
        engine = create_engine(db_url)
        inspector = inspect(engine)
        tables = set(inspector.get_table_names())
        assert "users" in tables
        assert "portfolio_holdings" in tables
        assert "alembic_version" in tables

        with engine.connect() as conn:
            mc = MigrationContext.configure(conn)
            diff = compare_metadata(mc, Base.metadata)
            assert diff == [], f"Schema drift detected between migration and models: {diff}"
        engine.dispose()

        command.downgrade(alembic_cfg, "base")
        engine = create_engine(db_url)
        inspector = inspect(engine)
        tables_after_downgrade = set(inspector.get_table_names())
        assert tables_after_downgrade == {"alembic_version"}
        engine.dispose()
    finally:
        get_settings.cache_clear()


def test_security_primitives_work() -> None:
    """Verify bcrypt hashing and JWT encode/decode utilities."""
    hashed = hash_password("StrongPass123!")
    assert hashed != "StrongPass123!"
    assert verify_password("StrongPass123!", hashed) is True
    assert verify_password("WrongPass!", hashed) is False

    token = create_access_token("user-123")
    payload = decode_access_token(token)
    assert payload["sub"] == "user-123"


def test_celery_app_configured() -> None:
    """Verify Celery app loads cleanly."""
    assert celery_app.main == "stockpulse"
