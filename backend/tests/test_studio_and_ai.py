from types import SimpleNamespace

import cv2
import numpy as np
import pytest

from app.services import performance_pipeline
from app.core.config import settings
from app.services.performance_pipeline import analyze_video, calculate_angle, inspect_video
from app.services.vision_pipeline import CricketVisionPipeline, calculate_torso_lean


class _NoPoseDetector:
    def __enter__(self):
        return self

    def __exit__(self, *_):
        return None

    def detect(self, _image):
        return SimpleNamespace(pose_landmarks=[])


def _create_video(path, frame_count=12):
    writer = cv2.VideoWriter(
        str(path),
        cv2.VideoWriter_fourcc(*"MJPG"),
        12.0,
        (128, 128),
    )
    if not writer.isOpened():
        pytest.skip("OpenCV MJPG writer is unavailable in this environment.")
    for _ in range(frame_count):
        writer.write(np.zeros((128, 128, 3), dtype=np.uint8))
    writer.release()


def test_geometric_angle_calculator():
    assert calculate_angle((0.0, 1.0), (0.0, 0.0), (1.0, 0.0)) == pytest.approx(90.0)
    assert calculate_angle((-1.0, 0.0), (0.0, 0.0), (1.0, 0.0)) == pytest.approx(180.0)
    with pytest.raises(ValueError):
        calculate_angle((0.0, 0.0), (0.0, 0.0), (1.0, 0.0))


def test_torso_lean_calculator():
    assert calculate_torso_lean((100.0, 200.0), (100.0, 100.0)) == 0.0
    assert calculate_torso_lean((100.0, 200.0), (120.0, 100.0)) == pytest.approx(11.3, abs=0.1)


def test_metrics_are_calculated_from_landmarks_without_clipping():
    landmarks = {
        name: {"x": 0.5, "y": 0.5, "visibility": 1.0}
        for name in performance_pipeline.LANDMARK_NAMES
    }
    landmarks.update({
        "left_hip": {"x": 0.5, "y": 0.2, "visibility": 1.0},
        "left_knee": {"x": 0.5, "y": 0.5, "visibility": 1.0},
        "left_ankle": {"x": 0.8, "y": 0.5, "visibility": 1.0},
        "nose": {"x": 0.6, "y": 0.4, "visibility": 1.0},
    })
    baseline = {name: dict(value) for name, value in landmarks.items()}
    baseline["nose"]["x"] = 0.5

    assert performance_pipeline._metric_value("knee_flexion_left", landmarks, baseline) == pytest.approx(90)
    assert performance_pipeline._metric_value("head_displacement", landmarks, baseline) == pytest.approx(10 / (2**0.5))


def test_legacy_pipeline_does_not_return_synthetic_readings():
    with pytest.raises(ValueError, match="Insufficient pose data"):
        CricketVisionPipeline().analyze_deliveries()


def test_opencv_video_metadata_and_no_pose_empty_report(tmp_path, monkeypatch):
    monkeypatch.setattr(performance_pipeline, "create_pose_landmarker", _NoPoseDetector)
    video_path = tmp_path / "empty-scene.avi"
    _create_video(video_path)
    metadata = inspect_video(str(video_path))
    assert metadata["frame_rate"] == pytest.approx(12)
    assert metadata["frame_count"] == 12
    assert metadata["duration"] == pytest.approx(1.0)

    result = analyze_video(str(video_path), str(tmp_path), "analysis-test", "side_on")
    assert result["pose_detection"]["sampled_frame_count"] > 0
    assert result["pose_detection"]["frames_with_pose"] == 0
    assert result["empty_reason"]
    assert all(metric["metric_value"] is None for metric in result["metrics"])
    assert all(metric["availability_status"] == "unavailable" for metric in result["metrics"])


def test_upload_requires_readable_video(client, auth_headers, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "PERFORMANCE_VIDEO_DIR", str(tmp_path))
    response = client.post(
        "/api/v1/studio/videos",
        headers=auth_headers,
        files={"file": ("invalid.mp4", b"not a video", "video/mp4")},
        data={"camera_angle": "side_on"},
    )
    assert response.status_code == 400
    assert "video" in response.json()["detail"].lower()


def test_upload_process_report_and_delete(client, auth_headers, scout_auth_headers, tmp_path, monkeypatch):
    monkeypatch.setattr(performance_pipeline, "create_pose_landmarker", _NoPoseDetector)
    monkeypatch.setattr(settings, "PERFORMANCE_VIDEO_DIR", str(tmp_path))
    video_path = tmp_path / "test-video.avi"
    _create_video(video_path)

    uploaded = client.post(
        "/api/v1/studio/videos",
        headers=auth_headers,
        files={"file": ("practice.avi", video_path.read_bytes(), "video/x-msvideo")},
        data={"camera_angle": "front_on"},
    )
    assert uploaded.status_code == 201
    video = uploaded.json()
    assert video["camera_angle"] == "front_on"
    assert video["duration"] == pytest.approx(1.0)
    assert "storage_reference" not in video
    private_file = client.get(
        f"/api/v1/studio/videos/{video['id']}/file", headers=auth_headers
    )
    assert private_file.status_code == 200
    assert private_file.content == video_path.read_bytes()

    denied = client.get(f"/api/v1/studio/videos/{video['id']}", headers=scout_auth_headers)
    assert denied.status_code == 403
    assert client.get(
        f"/api/v1/studio/videos/{video['id']}/file", headers=scout_auth_headers
    ).status_code == 403

    started = client.post(f"/api/v1/studio/videos/{video['id']}/analyze", headers=auth_headers)
    assert started.status_code == 202
    analysis_id = started.json()["id"]
    report = client.get(f"/api/v1/studio/video-analyses/{analysis_id}", headers=auth_headers)
    assert report.status_code == 200
    report_data = report.json()
    assert report_data["processing_status"] == "completed"
    assert report_data["result"]["pose_detection"]["frames_with_pose"] == 0
    assert report_data["result"]["empty_reason"]
    assert all(metric["metric_value"] is None for metric in report_data["metrics"])

    deleted = client.delete(f"/api/v1/studio/videos/{video['id']}", headers=auth_headers)
    assert deleted.status_code == 200
    assert not list(tmp_path.glob("vu-*"))
    assert client.get(
        f"/api/v1/studio/video-analyses/{analysis_id}", headers=auth_headers
    ).status_code == 404


def test_upload_rejects_mime_extension_mismatch(client, auth_headers):
    response = client.post(
        "/api/v1/studio/videos",
        headers=auth_headers,
        files={"file": ("practice.mp4", b"invalid", "image/jpeg")},
    )
    assert response.status_code == 400


def test_analysis_rejects_multiple_detected_people(tmp_path, monkeypatch):
    class _MultiplePoseDetector(_NoPoseDetector):
        def detect(self, _image):
            return SimpleNamespace(pose_landmarks=[[], []])

    monkeypatch.setattr(performance_pipeline, "create_pose_landmarker", _MultiplePoseDetector)
    video_path = tmp_path / "multiple-people.avi"
    _create_video(video_path)
    with pytest.raises(ValueError, match="Multiple athletes"):
        analyze_video(str(video_path), str(tmp_path), "analysis-test", "side_on")
