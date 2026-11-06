import pytest
from app.core.security import create_access_token


def test_athlete_me_flow(client):
    # Register a new athlete user
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "freshathlete@orvyn.com",
            "name": "Arjun Sharma",
            "password": "Password123!",
            "role": "athlete",
        },
    )
    assert reg_res.status_code == 201
    token = reg_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Fetch current profile via /me
    me_res = client.get("/api/v1/athletes/me", headers=headers)
    assert me_res.status_code == 200
    profile = me_res.json()
    assert profile["name"] == "Arjun Sharma"
    assert profile["isOwner"] is True
    slug = profile["slug"]

    # 2. Update basic identity & cricket identity
    update_res = client.put(
        "/api/v1/athletes/me",
        headers=headers,
        json={
            "location": "Mumbai, Maharashtra",
            "bio": "Opening batter with strong back-foot technique.",
            "role": "Batter",
            "battingStyle": "Right-hand bat",
            "bowlingStyle": "Right-arm off spin",
            "level": "State",
            "primaryFormat": "T20",
            "yearsOfExperience": 6,
            "preferredPosition": "Opening batter (1-2)",
            "currentTeam": "Mumbai Ranji Colts",
            "gender": "Male",
            "showDob": False,
            "showAge": True,
            "visibility": "public",
        },
    )
    assert update_res.status_code == 200
    updated = update_res.json()
    assert updated["location"] == "Mumbai, Maharashtra"
    assert updated["preferredPosition"] == "Opening batter (1-2)"
    assert updated["primaryFormat"] == "T20"

    # 3. Update Performance Statistics
    stats_res = client.put(
        "/api/v1/athletes/me/statistics",
        headers=headers,
        json={
            "matches": 35,
            "runs": 1420,
            "battingAvg": 44.37,
            "strikeRate": 138.5,
            "highestScore": "118*",
            "wickets": 8,
            "bowlingAvg": 22.5,
            "economy": 6.8,
            "bestBowling": "3/18",
            "catches": 14,
            "stumpings": 0,
            "statsSource": "MCA Official League Scorebook",
        },
    )
    assert stats_res.status_code == 200
    stats_data = stats_res.json()["stats"]
    assert stats_data["runs"] == 1420
    assert stats_data["highestScore"] == "118*"
    assert stats_data["catches"] == 14
    assert stats_data["statsSource"] == "MCA Official League Scorebook"

    # 4. Add Career Entry
    career_res = client.post(
        "/api/v1/athletes/me/career",
        headers=headers,
        json={
            "team": "Shivaji Park Gymkhana",
            "kind": "Club",
            "roleInTeam": "Opening Batter",
            "from_year": 2021,
            "to_year": "Present",
            "note": "Top run-scorer in Kanga League division B",
        },
    )
    assert career_res.status_code == 200
    career_entries = career_res.json()["career"]
    assert len(career_entries) >= 1
    entry_id = career_entries[0]["id"]

    # Edit Career Entry
    edit_career = client.put(
        f"/api/v1/athletes/me/career/{entry_id}",
        headers=headers,
        json={
            "roleInTeam": "Team Captain & Opener",
            "note": "Led team to divisional championship",
        },
    )
    assert edit_career.status_code == 200

    # 5. Add Achievement
    ach_res = client.post(
        "/api/v1/athletes/me/achievements",
        headers=headers,
        json={
            "title": "Player of the Series - Purshottam Shield",
            "description": "Scored 340 runs across 4 knockout matches",
            "category": "Award",
            "year": 2025,
            "issuer": "Mumbai Cricket Association",
            "verified": False,
        },
    )
    assert ach_res.status_code == 200
    achievements = ach_res.json()["achievements"]
    assert len(achievements) >= 1
    ach_id = achievements[0]["id"]

    # 6. Add Media Upload Record
    media_res = client.post(
        "/api/v1/athletes/me/media",
        headers=headers,
        json={
            "mediaType": "image",
            "category": "match_photo",
            "url": "/media/test_match_photo.jpg",
            "title": "Cover drive during semi-final",
            "description": "Wankhede Stadium, 2025",
            "isPublic": True,
        },
    )
    assert media_res.status_code == 200
    media_items = media_res.json()["media"]
    assert len(media_items) >= 1
    media_id = media_items[0]["id"]

    # 7. Check Dynamic Profile Completion
    final_profile = client.get("/api/v1/athletes/me", headers=headers).json()
    assert final_profile["completionPercentage"] >= 80

    # 8. Test Public Visibility by other user
    public_res = client.get(f"/api/v1/athletes/{slug}")
    assert public_res.status_code == 200
    public_data = public_res.json()
    assert public_data["isOwner"] is False
    assert public_data["name"] == "Arjun Sharma"
    # Date of birth should be masked since showDob was False
    assert public_data["dateOfBirth"] is None

    # 9. Test Unauthorized Edit Protection
    # Create a second user
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "otheruser@orvyn.com",
            "name": "Other Player",
            "password": "Password123!",
            "role": "athlete",
        },
    )
    login_other = client.post(
        "/api/v1/auth/login",
        json={"email": "otheruser@orvyn.com", "password": "Password123!"},
    )
    other_token = login_other.json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}

    # Attempt to edit Arjun Sharma's profile using other user's token
    hack_res = client.put(
        f"/api/v1/athletes/{slug}",
        headers=other_headers,
        json={"name": "Hacked Name"},
    )
    assert hack_res.status_code == 403

    # 10. Delete Media Item
    del_media = client.delete(f"/api/v1/athletes/me/media/{media_id}", headers=headers)
    assert del_media.status_code == 200

    # 11. Delete Achievement
    del_ach = client.delete(f"/api/v1/athletes/me/achievements/{ach_id}", headers=headers)
    assert del_ach.status_code == 200

    # 12. Delete Career Entry
    del_career = client.delete(f"/api/v1/athletes/me/career/{entry_id}", headers=headers)
    assert del_career.status_code == 200
