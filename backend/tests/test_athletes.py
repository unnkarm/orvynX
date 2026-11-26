def test_list_athletes(client):
    response = client.get("/api/v1/athletes/")
    assert response.status_code == 200
    athletes = response.json()
    assert len(athletes) >= 4
    # Check shape
    first = athletes[0]
    assert "slug" in first
    assert "name" in first
    assert "stats" in first
    assert "runs" in first["stats"]


def test_filter_athletes_by_role(client):
    response = client.get("/api/v1/athletes/?role=Batter")
    assert response.status_code == 200
    athletes = response.json()
    assert all(a["role"] == "Batter" for a in athletes)


def test_search_athletes_by_location(client):
    response = client.get("/api/v1/athletes/?q=Kolkata")
    assert response.status_code == 200
    athletes = response.json()
    assert len(athletes) >= 1
    assert any("Kolkata" in a["location"] for a in athletes)


def test_sort_athletes_by_runs(client):
    response = client.get("/api/v1/athletes/?sort=runs")
    assert response.status_code == 200
    athletes = response.json()
    runs_list = [a["stats"]["runs"] for a in athletes]
    assert runs_list == sorted(runs_list, reverse=True)


def test_get_athlete_by_slug(client):
    response = client.get("/api/v1/athletes/aarav-sen")
    assert response.status_code == 200
    athlete = response.json()
    assert athlete["slug"] == "aarav-sen"
    assert athlete["name"] == "Aarav Sen"
    assert len(athlete["career"]) > 0
    assert len(athlete["achievements"]) > 0


def test_get_nonexistent_athlete(client):
    response = client.get("/api/v1/athletes/non-existent-slug")
    assert response.status_code == 404


def test_update_athlete_profile(client, auth_headers):
    unauth = client.put(
        "/api/v1/athletes/aarav-sen",
        json={"bio": "Unauthorized attempt"},
    )
    assert unauth.status_code == 401

    response = client.put(
        "/api/v1/athletes/aarav-sen",
        headers=auth_headers,
        json={
            "bio": "Updated bio: Left-handed top-order batter training for state trials.",
            "stats": {"runs": 1750, "matches": 43},
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["bio"] == "Updated bio: Left-handed top-order batter training for state trials."
    assert data["stats"]["runs"] == 1750


def test_add_achievement(client, auth_headers):
    unauth = client.post(
        "/api/v1/athletes/aarav-sen/achievements",
        json={"title": "Unauthorized", "year": 2026, "issuer": "Test"},
    )
    assert unauth.status_code == 401

    response = client.post(
        "/api/v1/athletes/aarav-sen/achievements",
        headers=auth_headers,
        json={
            "title": "Selected for Zonal Training Camp",
            "year": 2026,
            "issuer": "East Zone Cricket Association",
            "verified": True,
        },
    )
    assert response.status_code == 200
    achievements = response.json()["achievements"]
    assert any(a["title"] == "Selected for Zonal Training Camp" for a in achievements)
