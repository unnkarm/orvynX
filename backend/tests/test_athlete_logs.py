from datetime import date, datetime, timedelta, timezone

from app.models.analysis import MovementMetric, PerformanceAnalysis, VideoUpload
from app.models.athlete import AthleteProfile


def test_training_sessions_feed_activity_summary(client, auth_headers):
    session = client.post(
        "/api/v1/athlete-logs/sessions",
        headers=auth_headers,
        json={
            "activity_type": "practice",
            "activity_date": date.today().isoformat(),
            "title": "Batting nets",
            "duration_minutes": 75,
        },
    )
    assert session.status_code == 201
    assert session.json()["activity_type"] == "practice"

    summary = client.get("/api/v1/athlete-logs/summary?days=90", headers=auth_headers)
    assert summary.status_code == 200
    data = summary.json()
    assert data["training_sessions"] == 1
    assert data["activity_days"] == 1
    assert data["training_types"] == {"practice": 1}
    assert data["events"][0]["title"] == "Batting nets"


def test_match_timeline_totals_come_from_over_data(client, auth_headers):
    response = client.post(
        "/api/v1/athlete-logs/matches",
        headers=auth_headers,
        json={
            "played_on": date.today().isoformat(),
            "opponent": "Riverside CC",
            "competition": "District League",
            "match_format": "T20",
            "innings": [
                {"over": 1, "runs": 8, "wickets": 0, "boundaries": 1, "legal_balls": 6},
                {"over": 2, "runs": 4, "wickets": 1, "boundaries": 0, "legal_balls": 6},
            ],
        },
    )
    assert response.status_code == 201
    record = response.json()
    assert record["runs"] == 12
    assert record["wickets"] == 1
    assert record["boundaries"] == 1
    assert record["legal_balls"] == 12
    assert [over["over"] for over in record["innings"]] == [1, 2]


def test_activity_records_are_private_to_athlete_and_validate_dates(client, auth_headers, scout_auth_headers):
    future = client.post(
        "/api/v1/athlete-logs/sessions",
        headers=auth_headers,
        json={
            "activity_type": "recovery",
            "activity_date": "2999-01-01",
            "title": "Recovery",
        },
    )
    assert future.status_code == 422

    forbidden = client.post(
        "/api/v1/athlete-logs/sessions",
        headers=scout_auth_headers,
        json={
            "activity_type": "practice",
            "activity_date": date.today().isoformat(),
            "title": "Not an athlete record",
        },
    )
    assert forbidden.status_code == 403


def test_match_overs_must_be_contiguous(client, auth_headers):
    response = client.post(
        "/api/v1/athlete-logs/matches",
        headers=auth_headers,
        json={
            "played_on": date.today().isoformat(),
            "opponent": "Riverside CC",
            "match_format": "T20",
            "innings": [
                {"over": 1, "runs": 8},
                {"over": 3, "runs": 4},
            ],
        },
    )
    assert response.status_code == 422


def test_scout_radar_only_uses_explicit_match_and_opportunity_opt_ins(client, auth_headers, scout_auth_headers):
    profile = client.put(
        "/api/v1/athletes/me",
        headers=auth_headers,
        json={"openToOpportunities": True},
    )
    assert profile.status_code == 200
    assert profile.json()["openToOpportunities"] is True

    match = client.post(
        "/api/v1/athlete-logs/matches",
        headers=auth_headers,
        json={
            "played_on": date.today().isoformat(),
            "opponent": "Riverside CC",
            "match_format": "T20",
            "visible_to_scouts": True,
            "innings": [{"over": 1, "runs": 8}],
        },
    )
    assert match.status_code == 201
    assert match.json()["visible_to_scouts"] is True

    scout_profiles = client.get("/api/v1/athletes/", headers=scout_auth_headers)
    aarav = next(player for player in scout_profiles.json() if player["slug"] == "aarav-sen")
    assert aarav["openToOpportunities"] is True
    assert aarav["recentMatchDate"] == date.today().isoformat()

    public_profiles = client.get("/api/v1/athletes/")
    public_aarav = next(player for player in public_profiles.json() if player["slug"] == "aarav-sen")
    assert public_aarav["recentMatchDate"] is None

    client.put("/api/v1/athletes/me", headers=auth_headers, json={"openToOpportunities": False})


def test_private_profiles_are_not_returned_to_scout_discovery(client, auth_headers, scout_auth_headers):
    updated = client.put(
        "/api/v1/athletes/me",
        headers=auth_headers,
        json={"visibility": "private"},
    )
    assert updated.status_code == 200
    scout_profiles = client.get("/api/v1/athletes/", headers=scout_auth_headers)
    assert all(player["slug"] != "aarav-sen" for player in scout_profiles.json())
    client.put("/api/v1/athletes/me", headers=auth_headers, json={"visibility": "public"})


def test_activity_recap_compares_only_reports_with_matching_camera_angle(client, auth_headers, db):
    athlete = db.query(AthleteProfile).filter(AthleteProfile.slug == "aarav-sen").one()
    now = datetime.now(timezone.utc)

    def add_report(suffix, camera_angle, created_at, value):
        video = VideoUpload(
            id=f"test-video-{suffix}",
            athlete_id=athlete.id,
            storage_reference=f"test-{suffix}.mp4",
            original_filename=f"session-{suffix}.mp4",
            camera_angle=camera_angle,
        )
        report = PerformanceAnalysis(
            id=f"test-analysis-{suffix}",
            video_id=video.id,
            athlete_id=athlete.id,
            processing_status="completed",
            created_at=created_at,
        )
        metric = MovementMetric(
            id=f"test-metric-{suffix}",
            analysis_id=report.id,
            metric_name="knee_flexion_left",
            metric_value=value,
            unit="degrees",
            availability_status="available",
        )
        db.add_all([video, report, metric])
        return video, report

    side_a = add_report("side-a", "side_on", now - timedelta(hours=2), 32.0)
    side_b = add_report("side-b", "side_on", now - timedelta(hours=1), 35.0)
    db.commit()
    summary = client.get("/api/v1/athlete-logs/summary?days=90", headers=auth_headers).json()
    assert summary["movement_comparisons"][0]["change"] == 3.0
    assert summary["movement_comparisons"][0]["earlier_samples"] == 1

    front_report = add_report("front", "front_on", now, 45.0)
    db.commit()
    summary = client.get("/api/v1/athlete-logs/summary?days=90", headers=auth_headers).json()
    assert summary["movement_comparisons"] == []

    for video, report in [side_a, side_b, front_report]:
        db.delete(report)
        db.delete(video)
    db.commit()
