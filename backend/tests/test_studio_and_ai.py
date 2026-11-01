from app.services.vision_pipeline import calculate_angle, calculate_torso_lean


def test_geometric_angle_calculator():
    # Right angle: (0, 1) -> (0, 0) -> (1, 0) should be 90 degrees
    a = (0.0, 1.0)
    b = (0.0, 0.0)
    c = (1.0, 0.0)
    angle = calculate_angle(a, b, c)
    assert abs(angle - 90.0) < 0.1

    # Straight line: (-1, 0) -> (0, 0) -> (1, 0) should be 180 degrees
    a = (-1.0, 0.0)
    b = (0.0, 0.0)
    c = (1.0, 0.0)
    angle = calculate_angle(a, b, c)
    assert abs(angle - 180.0) < 0.1


def test_torso_lean_calculator():
    # Upright torso: hip at (100, 200), shoulder at (100, 100) -> 0 degrees from vertical
    hip_mid = (100.0, 200.0)
    shoulder_mid = (100.0, 100.0)
    lean = calculate_torso_lean(hip_mid, shoulder_mid)
    assert lean == 0.0

    # Leaning forward: hip at (100, 200), shoulder at (120, 100)
    shoulder_mid_lean = (120.0, 100.0)
    lean_deg = calculate_torso_lean(hip_mid, shoulder_mid_lean)
    assert 10.0 <= lean_deg <= 15.0


def test_get_demo_report(client):
    response = client.get("/api/v1/studio/demo-report")
    assert response.status_code == 200
    report = response.json()
    assert report["status"] == "completed"
    assert "deliveries" in report
    assert len(report["deliveries"]) >= 8
    assert "summary" in report
    summary = report["summary"]
    assert "averageHeadMovement" in summary or "average_head_movement" in summary
    assert "stanceSpread" in summary or "stance_spread" in summary
    assert "mlInsights" in report or "ml_insights" in report


def test_analyze_video_json(client):
    response = client.post(
        "/api/v1/studio/analyze-json",
        json={
            "clip_name": "Test Net Session",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["clip"] == "Test Net Session"
    assert len(data["deliveries"]) >= 8
    # Ensure outlier flags are present from Scikit-Learn
    outliers = [d for d in data["deliveries"] if d.get("isOutlier")]
    assert len(outliers) > 0  # Deliveries with high deviation flagged
