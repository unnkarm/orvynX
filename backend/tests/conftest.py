import os
import sys

# Configure environment for tests before importing app
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["MPLCONFIGDIR"] = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads", "mpl"))
os.makedirs(os.environ["MPLCONFIGDIR"], exist_ok=True)

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.api.deps import get_db
from app.core.database import Base
import app.core.database as core_db
from app.core.rate_limit import rate_limiter
from app.core.security import create_access_token
from app.db.init_db import init_db
from app.main import app

# In-memory SQLite for isolated, fast, and deterministic testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
core_db.SessionLocal = TestingSessionLocal
core_db.engine = engine


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        init_db(db)
    finally:
        db.close()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    rate_limiter.reset()
    yield
    rate_limiter.reset()


@pytest.fixture
def db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers():
    token = create_access_token(
        subject="1",
        role="athlete",
        name="Aarav Sen",
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def org_auth_headers():
    token = create_access_token(
        subject="3",
        role="organization",
        name="Bengal Cricket Association",
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def scout_auth_headers():
    token = create_access_token(
        subject="2",
        role="scout",
        name="Vikram Rathore",
    )
    return {"Authorization": f"Bearer {token}"}
