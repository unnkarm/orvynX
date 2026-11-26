import logging
import socket
from typing import Generator
from urllib.parse import urlparse
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.core.config import settings

logger = logging.getLogger(__name__)


def is_postgres_reachable(url: str) -> bool:
    if not url.startswith("postgresql"):
        return False
    try:
        parsed = urlparse(url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.1)
        res = s.connect_ex((host, port))
        s.close()
        return res == 0
    except Exception:
        return False


import os

# Deterministically find orvyn.db
_backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
_sqlite_file = os.path.join(_backend_dir, "orvyn.db")
if not os.path.exists(_sqlite_file):
    # Try parent directory
    _parent_sqlite = os.path.abspath(os.path.join(_backend_dir, "..", "orvyn.db"))
    if os.path.exists(_parent_sqlite):
        _sqlite_file = _parent_sqlite

_sqlite_url = f"sqlite:///{_sqlite_file.replace(os.sep, '/')}"

connect_args = {}
if settings.is_production:
    if not settings.DATABASE_URL.startswith("postgresql"):
        raise RuntimeError("Production requires a PostgreSQL DATABASE_URL.")
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 5},
    )
elif settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False, "timeout": 30}
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        connect_args=connect_args,
    )
elif is_postgres_reachable(settings.DATABASE_URL):
    try:
        engine = create_engine(
            settings.DATABASE_URL,
            pool_pre_ping=True,
            connect_args={"connect_timeout": 2},
        )
    except Exception as e:
        logger.warning(f"Could not connect to database {settings.DATABASE_URL}: {e}. Falling back to SQLite.")
        engine = create_engine(
            _sqlite_url,
            pool_pre_ping=True,
            connect_args={"check_same_thread": False, "timeout": 30},
        )
else:
    logger.info(f"PostgreSQL unreachable on host/port. Using local SQLite database ({_sqlite_url}).")
    engine = create_engine(
        _sqlite_url,
        pool_pre_ping=True,
        connect_args={"check_same_thread": False, "timeout": 30},
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """Dependency that yields a database session and safely closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
