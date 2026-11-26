import pytest

from app.core.config import Settings
from app.core.rate_limit import rate_limiter
from app.core.security import verify_password


def test_public_admin_registration_is_blocked(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "attacker@example.com",
            "name": "Malicious Admin",
            "role": "admin",
            "password": "strongpassword123",
        },
    )
    assert response.status_code == 400
    assert "Invalid role" in response.json()["detail"]


def test_email_normalization_on_register_and_login(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "MixedCase.Player@Example.COM",
            "name": "Mixed Case",
            "role": "athlete",
            "password": "strongpassword123",
        },
    )
    assert reg.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "mixedcase.player@example.com",
            "password": "strongpassword123",
        },
    )
    assert login.status_code == 200
    assert "access_token" in login.json()


def test_verify_password_never_accepts_plaintext_hash():
    assert verify_password("secret123", "secret123") is False
    assert verify_password("", "") is False


def test_production_settings_validation_rejects_insecure_defaults():
    insecure_secret = Settings(
        ENVIRONMENT="production",
        DATABASE_URL="postgresql://user:pass@db.example.com:5432/orvyn",
        CORS_ORIGINS=["https://orvyn.app"],
    )
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        insecure_secret.validate_production_settings()

    wildcard_cors = Settings(
        ENVIRONMENT="production",
        SECRET_KEY="a" * 40,
        DATABASE_URL="postgresql://user:pass@db.example.com:5432/orvyn",
        CORS_ORIGINS=["*"],
    )
    with pytest.raises(RuntimeError, match="CORS_ORIGINS"):
        wildcard_cors.validate_production_settings()

    sqlite_prod = Settings(
        ENVIRONMENT="production",
        SECRET_KEY="a" * 40,
        DATABASE_URL="sqlite:///./orvyn.db",
        CORS_ORIGINS=["https://orvyn.app"],
    )
    with pytest.raises(RuntimeError, match="SQLite"):
        sqlite_prod.validate_production_settings()

    valid_prod = Settings(
        ENVIRONMENT="production",
        SECRET_KEY="a" * 40,
        DATABASE_URL="postgresql://user:pass@db.example.com:5432/orvyn",
        CORS_ORIGINS=["https://orvyn.app"],
    )
    valid_prod.validate_production_settings()
    assert valid_prod.should_seed_demo_data() is False


def test_security_headers_present(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.headers.get("x-content-type-options") == "nosniff"
    assert res.headers.get("x-frame-options") == "DENY"
    assert res.headers.get("referrer-policy") == "strict-origin-when-cross-origin"


def test_auth_rate_limiter_enforces_429():
    from fastapi import HTTPException

    rate_limiter.reset()
    try:
        rate_limiter.check("test_scope:127.0.0.1", max_requests=2, window_seconds=60)
        rate_limiter.check("test_scope:127.0.0.1", max_requests=2, window_seconds=60)
        with pytest.raises(HTTPException) as exc_info:
            rate_limiter.check("test_scope:127.0.0.1", max_requests=2, window_seconds=60)
        assert exc_info.value.status_code == 429
        assert "Retry-After" in (exc_info.value.headers or {})
    finally:
        rate_limiter.reset()
