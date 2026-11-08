import pytest
from app.core.security import create_access_token


def test_role_registration_and_db_persistence(client):
    # 1. Athlete registration
    ath_res = client.post(
        "/api/v1/auth/register",
        json={"email": "new.athlete.role@example.com", "name": "Ravi Kumar", "role": "athlete", "password": "password123"},
    )
    assert ath_res.status_code == 201
    ath_data = ath_res.json()
    assert ath_data["role"] == "athlete"
    assert "access_token" in ath_data

    # 2. Scout registration
    scout_res = client.post(
        "/api/v1/auth/register",
        json={"email": "new.scout.role@example.com", "name": "Anil Kumble", "role": "scout", "password": "password123"},
    )
    assert scout_res.status_code == 201
    scout_data = scout_res.json()
    assert scout_data["role"] == "scout"

    # 3. Organization registration
    org_res = client.post(
        "/api/v1/auth/register",
        json={"email": "new.org.role@example.com", "name": "Delhi Daredevils Academy", "role": "organization", "password": "password123"},
    )
    assert org_res.status_code == 201
    org_data = org_res.json()
    assert org_data["role"] == "organization"

    # Verify DB persistence via /auth/me
    headers = {"Authorization": f"Bearer {org_data['access_token']}"}
    me_res = client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    me = me_res.json()
    assert me["role"] == "organization"
    assert me["name"] == "Delhi Daredevils Academy"


def test_scout_onboarding_and_profile(client):
    # Register scout
    res = client.post(
        "/api/v1/auth/register",
        json={"email": "scout.onboarding@example.com", "name": "Sanjay Manjrekar", "role": "scout", "password": "password123"},
    )
    token = res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Fetch initial scout profile
    get_res = client.get("/api/v1/scouts/me", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["name"] == "Sanjay Manjrekar"

    # Onboarding update
    update_res = client.put(
        "/api/v1/scouts/me",
        headers=headers,
        json={
            "designation": "Chief Talent Scout",
            "organization": "Mumbai Cricket Syndicate",
            "sports_covered": ["Cricket"],
            "location": "Mumbai, Maharashtra",
            "experience_years": 12,
            "accreditations": "BCCI Level 3 Certified Coach & ECB Scout",
            "bio": "Over a decade scouting youth talent across Western India.",
        },
    )
    assert update_res.status_code == 200
    updated = update_res.json()
    assert updated["designation"] == "Chief Talent Scout"
    assert updated["experience_years"] == 12
    assert updated["organization"] == "Mumbai Cricket Syndicate"


def test_scout_shortlist_and_contact_requests(client):
    # Register scout
    res = client.post(
        "/api/v1/auth/register",
        json={"email": "scout.radar@example.com", "name": "Rahul Dravid", "role": "scout", "password": "password123"},
    )
    scout_headers = {"Authorization": f"Bearer {res.json()['access_token']}"}

    # 1. Add athlete to shortlist
    add_res = client.post(
        "/api/v1/scouts/shortlist/aarav-sen",
        headers=scout_headers,
        json={"athlete_slug": "aarav-sen", "notes": "Solid top-order technique under pressure."},
    )
    assert add_res.status_code == 201
    assert add_res.json()["athlete_slug"] == "aarav-sen"

    # 2. View shortlist
    list_res = client.get("/api/v1/scouts/shortlist", headers=scout_headers)
    assert list_res.status_code == 200
    shortlist = list_res.json()
    assert any(item["athlete_slug"] == "aarav-sen" for item in shortlist)

    # 3. Send contact request to athlete
    cr_res = client.post(
        "/api/v1/scouts/contact-requests",
        headers=scout_headers,
        json={
            "athlete_slug": "aarav-sen",
            "subject": "Invitation to National Academy Trials",
            "message": "We have reviewed your recent batting metrics and would like to invite you for nets next Tuesday.",
        },
    )
    assert cr_res.status_code == 201
    cr_data = cr_res.json()
    assert cr_data["status"] == "Pending"
    assert cr_data["athlete_slug"] == "aarav-sen"
    cr_id = cr_data["id"]

    # 4. Athlete views received contact request
    login_aarav = client.post("/api/v1/auth/login", json={"email": "aarav@orvyn.com", "password": "password123"})
    aarav_headers = {"Authorization": f"Bearer {login_aarav.json()['access_token']}"}

    ath_cr_res = client.get("/api/v1/athletes/me/contact-requests", headers=aarav_headers)
    assert ath_cr_res.status_code == 200
    ath_requests = ath_cr_res.json()
    assert any(r["id"] == cr_id for r in ath_requests)

    # 5. Athlete responds to contact request
    status_res = client.patch(
        f"/api/v1/athletes/me/contact-requests/{cr_id}",
        headers=aarav_headers,
        json={"status": "Accepted"},
    )
    assert status_res.status_code == 200
    assert status_res.json()["status"] == "Accepted"

    # 6. Scout removes athlete from shortlist
    del_res = client.delete("/api/v1/scouts/shortlist/aarav-sen", headers=scout_headers)
    assert del_res.status_code == 200


def test_organization_onboarding_and_staff(client):
    # Register org
    res = client.post(
        "/api/v1/auth/register",
        json={"email": "apex.academy@example.com", "name": "Apex Cricket Academy", "role": "organization", "password": "password123"},
    )
    org_headers = {"Authorization": f"Bearer {res.json()['access_token']}"}

    # 1. Update organization profile (onboarding)
    upd_res = client.put(
        "/api/v1/organizations/me",
        headers=org_headers,
        json={
            "name": "Apex High Performance Cricket Academy",
            "org_type": "Academy",
            "sports_supported": ["Cricket"],
            "location": "Bengaluru, Karnataka",
            "contact_person": "Coach Anand",
            "contact_email": "apex.academy@example.com",
            "contact_phone": "+91 80 4123 4567",
            "website": "https://apexcricket.in",
            "about": "Premier training academy with turf wickets and video analytics.",
        },
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["name"] == "Apex High Performance Cricket Academy"

    # 2. Register a staff user (scout/coach)
    staff_user_res = client.post(
        "/api/v1/auth/register",
        json={"email": "assistant.coach@example.com", "name": "Praveen Kumar", "role": "coach", "password": "password123"},
    )
    assert staff_user_res.status_code == 201

    # 3. Add staff member to organization
    add_staff = client.post(
        "/api/v1/organizations/staff",
        headers=org_headers,
        json={"email": "assistant.coach@example.com", "role_in_org": "recruiter"},
    )
    assert add_staff.status_code == 201
    member_data = add_staff.json()
    assert member_data["email"] == "assistant.coach@example.com"
    assert member_data["role_in_org"] == "recruiter"
    member_id = member_data["id"]

    # 4. List staff members
    list_staff = client.get("/api/v1/organizations/staff", headers=org_headers)
    assert list_staff.status_code == 200
    assert len(list_staff.json()) >= 2  # creator admin + newly added staff

    # 5. Remove staff member
    del_staff = client.delete(f"/api/v1/organizations/staff/{member_id}", headers=org_headers)
    assert del_staff.status_code == 200


def test_cross_organization_permission_enforcement(client):
    # Org A creates an opportunity
    res_a = client.post(
        "/api/v1/auth/register",
        json={"email": "orga@example.com", "name": "Org A Club", "role": "organization", "password": "password123"},
    )
    headers_a = {"Authorization": f"Bearer {res_a.json()['access_token']}"}

    create_opp = client.post(
        "/api/v1/opportunities/",
        headers=headers_a,
        json={
            "type": "Trial",
            "title": "Org A U19 Trials",
            "organization": "Org A Club",
            "location": "Mumbai",
            "deadline": "2026-12-15",
            "ageCategories": ["Under 19"],
            "summary": "Exclusive trials for Org A.",
        },
    )
    assert create_opp.status_code == 201
    opp_id = create_opp.json()["id"]

    # Org B registers
    res_b = client.post(
        "/api/v1/auth/register",
        json={"email": "orgb@example.com", "name": "Org B Club", "role": "organization", "password": "password123"},
    )
    headers_b = {"Authorization": f"Bearer {res_b.json()['access_token']}"}

    # Org B attempts to modify Org A's opportunity -> MUST FAIL (403)
    hack_opp = client.put(
        f"/api/v1/opportunities/{opp_id}",
        headers=headers_b,
        json={"title": "Hacked Title by Org B"},
    )
    assert hack_opp.status_code == 403

    # Org B attempts to delete Org A's opportunity -> MUST FAIL (403)
    hack_del = client.delete(f"/api/v1/opportunities/{opp_id}", headers=headers_b)
    assert hack_del.status_code == 403

    # Athlete applies to Org A's opportunity
    login_aarav = client.post("/api/v1/auth/login", json={"email": "aarav@orvyn.com", "password": "password123"})
    aarav_headers = {"Authorization": f"Bearer {login_aarav.json()['access_token']}"}

    apply_res = client.post(f"/api/v1/opportunities/{opp_id}/apply", headers=aarav_headers)
    assert apply_res.status_code == 201

    # Org B attempts to modify applicant status on Org A's opportunity -> MUST FAIL (403)
    hack_applicant = client.patch(
        f"/api/v1/opportunities/{opp_id}/applicants/aarav-sen",
        headers=headers_b,
        json={"status": "Declined"},
    )
    assert hack_applicant.status_code == 403

    # Org A modifies applicant status -> SUCCEEDS (200)
    legit_applicant = client.patch(
        f"/api/v1/opportunities/{opp_id}/applicants/aarav-sen",
        headers=headers_a,
        json={"status": "Shortlisted"},
    )
    assert legit_applicant.status_code == 200
    assert legit_applicant.json()["status"] == "Shortlisted"


def test_athlete_cannot_impersonate_or_apply_for_others(client):
    # Register Athlete 1
    ath1_res = client.post(
        "/api/v1/auth/register",
        json={"email": "athlete1@example.com", "name": "Athlete One", "role": "athlete", "password": "password123"},
    )
    headers_1 = {"Authorization": f"Bearer {ath1_res.json()['access_token']}"}
    slug_1 = ath1_res.json()["slug"]

    # Register Athlete 2
    ath2_res = client.post(
        "/api/v1/auth/register",
        json={"email": "athlete2@example.com", "name": "Athlete Two", "role": "athlete", "password": "password123"},
    )
    headers_2 = {"Authorization": f"Bearer {ath2_res.json()['access_token']}"}
    slug_2 = ath2_res.json()["slug"]

    # Athlete 2 attempts to edit Athlete 1's profile -> 403
    hack_profile = client.put(
        f"/api/v1/athletes/{slug_1}",
        headers=headers_2,
        json={"name": "Tampered Name"},
    )
    assert hack_profile.status_code == 403

    # Athlete 2 attempts to apply using Athlete 1's slug -> 403
    hack_apply = client.post(
        f"/api/v1/opportunities/op-1/apply?athlete_slug={slug_1}",
        headers=headers_2,
    )
    assert hack_apply.status_code == 403


def test_unauthenticated_protected_endpoints(client):
    # Unauthenticated access to /me -> 401
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/athletes/me").status_code == 401
    assert client.get("/api/v1/scouts/me").status_code == 401
    assert client.get("/api/v1/organizations/me").status_code == 401

    # Fake / expired token -> 401
    bad_headers = {"Authorization": "Bearer invalid.expired.token"}
    assert client.get("/api/v1/auth/me", headers=bad_headers).status_code == 401
    assert client.get("/api/v1/scouts/me", headers=bad_headers).status_code == 401
