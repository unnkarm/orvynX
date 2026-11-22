from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main_module
from app.db.init_db import _upgrade_schema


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


def test_schema_upgrade_adds_postgres_compatible_legacy_columns():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE athletes (id INTEGER PRIMARY KEY)"))
        connection.execute(text("CREATE TABLE career_entries (id INTEGER PRIMARY KEY)"))

    with sessionmaker(bind=engine)() as db:
        _upgrade_schema(db)
        db.execute(text("INSERT INTO athletes (id) VALUES (1)"))
        db.commit()
        defaults = db.execute(
            text("SELECT show_age, show_dob, stats_verified FROM athletes WHERE id = 1")
        ).one()

    assert defaults == (1, 0, 0)
    assert "created_at" in {column["name"] for column in inspect(engine).get_columns("career_entries")}
    engine.dispose()
