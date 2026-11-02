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


connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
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
            "sqlite:///./orvyn.db",
            pool_pre_ping=True,
            connect_args={"check_same_thread": False},
        )
else:
    logger.info("PostgreSQL unreachable on host/port. Using local SQLite database (sqlite:///./orvyn.db).")
    engine = create_engine(
        "sqlite:///./orvyn.db",
        pool_pre_ping=True,
        connect_args={"check_same_thread": False},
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
