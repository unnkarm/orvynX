from app.services.ml_service import CricketMLService


def test_cricket_ml_service_outlier_detection():
    service = CricketMLService()
    deliveries = [
        {"delivery": 1, "head": 3.1, "frontFoot": 21.4, "kneeAngle": 148.0, "torsoLean": 11.0},
        {"delivery": 2, "head": 2.7, "frontFoot": 22.0, "kneeAngle": 150.0, "torsoLean": 10.0},
        {"delivery": 3, "head": 4.9, "frontFoot": 18.6, "kneeAngle": 147.0, "torsoLean": 14.0},
        {"delivery": 4, "head": 2.9, "frontFoot": 21.8, "kneeAngle": 149.0, "torsoLean": 11.0},
        {"delivery": 5, "head": 3.4, "frontFoot": 22.3, "kneeAngle": 151.0, "torsoLean": 12.0},
        {"delivery": 6, "head": 6.2, "frontFoot": 16.9, "kneeAngle": 145.0, "torsoLean": 17.0},
        {"delivery": 7, "head": 3.0, "frontFoot": 21.1, "kneeAngle": 148.0, "torsoLean": 10.0},
        {"delivery": 8, "head": 2.8, "frontFoot": 21.9, "kneeAngle": 150.0, "torsoLean": 11.0},
    ]

    enriched, summary, ml_insights = service.process_session(deliveries)

    assert len(enriched) == 8
    # Deliveries 3 and 6 should be detected as outliers
    outlier_deliveries = [d["delivery"] for d in enriched if d["isOutlier"]]
    assert 6 in outlier_deliveries

    # Check summary
    assert summary["total_deliveries"] == 8
    assert summary["stance_spread"] == 6.0  # 151 - 145
    assert summary["average_head_movement"] > 0
    assert 50 <= summary["technique_consistency_score"] <= 100

    # Check ML insights
    assert "IsolationForest" in ml_insights["algorithm"]
    assert "coaching_takeaway" in ml_insights
    assert len(ml_insights["clusters"]) == 8


def test_cricket_ml_empty_session():
    service = CricketMLService()
    enriched, summary, ml_insights = service.process_session([])
    assert enriched == []
    assert summary == {}
    assert ml_insights == {}
