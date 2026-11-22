from fastapi.testclient import TestClient
from sqlalchemy import inspect, create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main_module


def test_startup_creates_schema_for_empty_database(monkeypatch):
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    monkeypatch.setattr(main_module, "SessionLocal", sessionmaker(bind=engine))

    with TestClient(main_module.app) as client:
        assert client.get("/health").status_code == 200

    assert "users" in inspect(engine).get_table_names()
    engine.dispose()
