def test_register_athlete(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "new.athlete@example.com",
            "name": "Virat Sharma",
            "role": "athlete",
            "password": "strongpassword123",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["role"] == "athlete"
    assert data["name"] == "Virat Sharma"


def test_register_duplicate_email(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "duplicate@example.com",
            "name": "First User",
            "role": "scout",
            "password": "password123",
        },
    )
    # Duplicate attempt
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "duplicate@example.com",
            "name": "Second User",
            "role": "scout",
            "password": "password123",
        },
    )
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_login_success(client):
    # Pre-seeded user from init_db
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "aarav@orvyn.com",
            "password": "password123",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "athlete"


def test_login_invalid_password(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "aarav@orvyn.com",
            "password": "wrongpassword",
        },
    )
    assert response.status_code == 401


def test_get_current_user_me(client, auth_headers):
    response = client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "aarav@orvyn.com"
    assert data["name"] == "Aarav Sen"


def test_get_me_unauthorized(client):
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
