def test_list_opportunities(client):
    response = client.get("/api/v1/opportunities/")
    assert response.status_code == 200
    opps = response.json()
    assert len(opps) >= 5
    first = opps[0]
    assert "id" in first
    assert "title" in first
    assert "type" in first
    assert "deadline" in first


def test_filter_opportunities_by_type(client):
    response = client.get("/api/v1/opportunities/?type=Trial")
    assert response.status_code == 200
    opps = response.json()
    assert all(o["type"] == "Trial" for o in opps)


def test_create_opportunity(client, org_auth_headers):
    response = client.post(
        "/api/v1/opportunities/",
        json={
            "type": "Trial",
            "title": "Ranji Trophy Pre-Season Trials",
            "organization": "Bengal Cricket Association",
            "location": "Eden Gardens, Kolkata",
            "deadline": "2026-12-01",
            "ageCategories": ["Under 23", "Senior"],
            "summary": "Fast-bowlers and middle-order batters trial for pre-season nets.",
            "reviewed": True,
        },
        headers=org_auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Ranji Trophy Pre-Season Trials"
    assert data["type"] == "Trial"


def test_athlete_cannot_create_opportunity(client, auth_headers):
    response = client.post(
        "/api/v1/opportunities/",
        json={
            "type": "Trial",
            "title": "Athlete Fake Trial",
            "organization": "Aarav Club",
            "location": "Kolkata",
            "deadline": "2026-12-01",
            "ageCategories": ["Under 19"],
            "summary": "Should be rejected.",
            "reviewed": True,
        },
        headers=auth_headers,
    )
    assert response.status_code == 403


def test_apply_to_opportunity(client, auth_headers):
    response = client.post(
        "/api/v1/opportunities/op-2/apply?athlete_slug=aarav-sen",
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["slug"] == "aarav-sen"
    assert data["listingId"] == "op-2"
    assert data["status"] == "New"


def test_get_all_applications_org_only(client, org_auth_headers, auth_headers):
    # Athlete attempting to get all applications -> 403
    forbidden_res = client.get("/api/v1/opportunities/applications/all", headers=auth_headers)
    assert forbidden_res.status_code == 403

    # Organization viewing their applications -> 200
    org_res = client.get("/api/v1/opportunities/applications/all", headers=org_auth_headers)
    assert org_res.status_code == 200
    apps = org_res.json()
    assert isinstance(apps, list)


def test_update_applicant_status(client, org_auth_headers):
    response = client.patch(
        "/api/v1/opportunities/op-1/applicants/aarav-sen",
        json={"status": "Shortlisted"},
        headers=org_auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "Shortlisted"
