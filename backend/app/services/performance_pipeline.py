import logging
import math
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import cv2
import mediapipe as mp
import numpy as np
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.analysis import MovementMetric, PerformanceAnalysis, PoseFrame, VideoUpload

logger = logging.getLogger(__name__)
POSE = mp.solutions.pose
MODEL_VERSION = f"mediapipe-{mp.__version__}-pose"

LANDMARK_NAMES = {landmark.value: landmark.name.lower() for landmark in POSE.PoseLandmark}
SKELETON_CONNECTIONS = (
    (11, 12), (11, 13), (13, 15), (12, 14), (14, 16),
    (11, 23), (12, 24), (23, 24), (23, 25), (25, 27),
    (24, 26), (26, 28), (27, 29), (29, 31), (28, 30), (30, 32),
)
REQUIRED_METRIC_VISIBILITY = {
    "knee_flexion_left": ("left_hip", "left_knee", "left_ankle"),
    "knee_flexion_right": ("right_hip", "right_knee", "right_ankle"),
    "trunk_lean": ("left_shoulder", "right_shoulder", "left_hip", "right_hip"),
    "head_displacement": ("nose",),
    "hip_displacement": ("left_hip", "right_hip"),
    "shoulder_alignment": ("left_shoulder", "right_shoulder"),
    "left_ankle_displacement": ("left_ankle",),
    "right_ankle_displacement": ("right_ankle",),
}
METRIC_UNITS = {
    "knee_flexion_left": "degrees",
    "knee_flexion_right": "degrees",
    "trunk_lean": "degrees from vertical",
    "head_displacement": "% of frame diagonal",
    "hip_displacement": "% of frame diagonal",
    "shoulder_alignment": "degrees from horizontal",
    "left_ankle_displacement": "% of frame diagonal",
    "right_ankle_displacement": "% of frame diagonal",
}


def calculate_angle(
    first: Tuple[float, float],
    vertex: Tuple[float, float],
    last: Tuple[float, float],
) -> float:
    first_vector = np.asarray(first, dtype=float) - np.asarray(vertex, dtype=float)
    last_vector = np.asarray(last, dtype=float) - np.asarray(vertex, dtype=float)
    denominator = np.linalg.norm(first_vector) * np.linalg.norm(last_vector)
    if denominator == 0:
        raise ValueError("Joint angle is undefined when a limb segment has zero length.")
    cosine = float(np.clip(np.dot(first_vector, last_vector) / denominator, -1.0, 1.0))
    return float(math.degrees(math.acos(cosine)))


def _point(landmarks: Dict[str, Dict[str, float]], name: str) -> Tuple[float, float]:
    return landmarks[name]["x"], landmarks[name]["y"]


def _center(
    landmarks: Dict[str, Dict[str, float]], first: str, second: str
) -> Tuple[float, float]:
    p1, p2 = _point(landmarks, first), _point(landmarks, second)
    return (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2


def _landmark_confidence(landmarks: Dict[str, Dict[str, float]], names: Tuple[str, ...]) -> float:
    return min(landmarks[name]["visibility"] for name in names)


def _metric_value(
    name: str,
    landmarks: Dict[str, Dict[str, float]],
    baseline: Optional[Dict[str, Dict[str, float]]],
) -> Optional[float]:
    if name.startswith("knee_flexion"):
        side = "left" if name.endswith("left") else "right"
        angle = calculate_angle(
            _point(landmarks, f"{side}_hip"),
            _point(landmarks, f"{side}_knee"),
            _point(landmarks, f"{side}_ankle"),
        )
        return 180.0 - angle
    if name == "trunk_lean":
        hip = _center(landmarks, "left_hip", "right_hip")
        shoulders = _center(landmarks, "left_shoulder", "right_shoulder")
        dx, dy = shoulders[0] - hip[0], hip[1] - shoulders[1]
        return math.degrees(math.atan2(dx, dy))
    if name == "shoulder_alignment":
        left, right = _point(landmarks, "left_shoulder"), _point(landmarks, "right_shoulder")
        return math.degrees(math.atan2(right[1] - left[1], right[0] - left[0]))
    if name.endswith("_displacement") and baseline:
        key = name.removesuffix("_displacement")
        if key == "hip":
            current, initial = _center(landmarks, "left_hip", "right_hip"), _center(baseline, "left_hip", "right_hip")
        elif key == "head":
            current, initial = _point(landmarks, "nose"), _point(baseline, "nose")
        else:
            current, initial = _point(landmarks, key), _point(baseline, key)
        return math.hypot(current[0] - initial[0], current[1] - initial[1]) * 100 / math.sqrt(2)
    return None


def inspect_video(path: str) -> Dict[str, float]:
    capture = cv2.VideoCapture(path)
    try:
        if not capture.isOpened():
            raise ValueError("The uploaded file could not be opened as a video.")
        fps = float(capture.get(cv2.CAP_PROP_FPS))
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if fps <= 0 or frame_count <= 0 or width <= 0 or height <= 0:
            raise ValueError("The uploaded video has invalid or unreadable metadata.")
        duration = frame_count / fps
        if duration > settings.PERFORMANCE_MAX_VIDEO_SECONDS:
            raise ValueError(
                f"Video is longer than the {settings.PERFORMANCE_MAX_VIDEO_SECONDS}-second limit."
            )
        return {
            "frame_rate": fps,
            "frame_count": frame_count,
            "width": width,
            "height": height,
            "duration": duration,
        }
    finally:
        capture.release()


def analyze_video(
    video_path: str,
    overlay_dir: str,
    analysis_id: str,
    camera_angle: str,
) -> Dict[str, Any]:
    metadata = inspect_video(video_path)
    interval = max(0.1, settings.PERFORMANCE_SAMPLE_INTERVAL_SECONDS)
    sample_limit = max(1, settings.PERFORMANCE_MAX_SAMPLED_FRAMES)
    sample_count = min(sample_limit, max(1, math.ceil(metadata["duration"] / interval)))
    effective_interval = metadata["duration"] / sample_count if sample_count > 1 else 0
    sample_times = [min(i * effective_interval, metadata["duration"]) for i in range(sample_count)]
    overlay_targets = {0, sample_count // 2, sample_count - 1}
    frames: List[Dict[str, Any]] = []
    capture = cv2.VideoCapture(video_path)
    try:
        if not capture.isOpened():
            raise ValueError("The uploaded file could not be reopened for analysis.")
        with POSE.Pose(
            static_image_mode=True,
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=0.5,
        ) as pose:
            for sample_index, timestamp in enumerate(sample_times):
                capture.set(cv2.CAP_PROP_POS_MSEC, timestamp * 1000)
                ok, image = capture.read()
                if not ok:
                    continue
                frame_number = int(round(timestamp * metadata["frame_rate"]))
                result = pose.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                landmark_data: Dict[str, Dict[str, float]] = {}
                if result.pose_landmarks:
                    for index, landmark in enumerate(result.pose_landmarks.landmark):
                        landmark_data[LANDMARK_NAMES[index]] = {
                            "x": float(landmark.x),
                            "y": float(landmark.y),
                            "z": float(landmark.z),
                            "visibility": float(landmark.visibility),
                        }

                quality = (
                    float(np.mean([item["visibility"] for item in landmark_data.values()]))
                    if landmark_data else 0.0
                )
                frame: Dict[str, Any] = {
                    "frame_number": frame_number,
                    "timestamp": timestamp,
                    "landmarks": landmark_data,
                    "detection_quality": quality,
                }
                if landmark_data and sample_index in overlay_targets:
                    for start, end in SKELETON_CONNECTIONS:
                        first = result.pose_landmarks.landmark[start]
                        last = result.pose_landmarks.landmark[end]
                        if min(first.visibility, last.visibility) < settings.PERFORMANCE_MIN_LANDMARK_VISIBILITY:
                            continue
                        p1 = (int(first.x * metadata["width"]), int(first.y * metadata["height"]))
                        p2 = (int(last.x * metadata["width"]), int(last.y * metadata["height"]))
                        cv2.line(image, p1, p2, (60, 170, 105), 2)
                    for landmark in result.pose_landmarks.landmark:
                        if landmark.visibility >= settings.PERFORMANCE_MIN_LANDMARK_VISIBILITY:
                            center = (int(landmark.x * metadata["width"]), int(landmark.y * metadata["height"]))
                            cv2.circle(image, center, 4, (30, 90, 50), -1)
                    overlay_name = f"{analysis_id}-{frame_number}.jpg"
                    if not cv2.imwrite(os.path.join(overlay_dir, overlay_name), image):
                        raise OSError("Could not save an annotated pose frame.")
                    frame["overlay_reference"] = overlay_name
                frames.append(frame)
    finally:
        capture.release()

    metrics: List[Dict[str, Any]] = []
    baseline_by_name: Dict[str, Dict[str, Dict[str, float]]] = {}
    metric_names = tuple(REQUIRED_METRIC_VISIBILITY)
    for frame in frames:
        landmarks = frame["landmarks"]
        if landmarks:
            for name in metric_names:
                required = REQUIRED_METRIC_VISIBILITY[name]
                if all(
                    key in landmarks
                    and landmarks[key]["visibility"] >= settings.PERFORMANCE_MIN_LANDMARK_VISIBILITY
                    for key in required
                ):
                    baseline_by_name.setdefault(name, landmarks)

    for frame in frames:
        landmarks = frame["landmarks"]
        for name, required in REQUIRED_METRIC_VISIBILITY.items():
            visible = bool(landmarks) and all(
                key in landmarks
                and landmarks[key]["visibility"] >= settings.PERFORMANCE_MIN_LANDMARK_VISIBILITY
                for key in required
            )
            baseline = baseline_by_name.get(name)
            value = _metric_value(name, landmarks, baseline) if visible else None
            metrics.append({
                "metric_name": name,
                "metric_value": value,
                "unit": METRIC_UNITS[name],
                "timestamp": frame["timestamp"],
                "frame_number": frame["frame_number"],
                "confidence": _landmark_confidence(landmarks, required) if visible else 0.0,
                "availability_status": "available" if value is not None else "unavailable",
                "details": {
                    "input_landmarks": list(required),
                    "frame_number": frame["frame_number"],
                    "visibility": {
                        key: landmarks[key]["visibility"] for key in required if key in landmarks
                    },
                    "reason": None if value is not None else (
                        "Required landmarks were not detected above the visibility threshold."
                    ),
                },
            })

    found_poses = sum(bool(frame["landmarks"]) for frame in frames)
    camera_note = {
        "side_on": "Side-on footage can help review trunk lean and stride movement.",
        "front_on": "Front-on footage can help review shoulder and hip alignment.",
        "other": "This camera angle may limit interpretation of some movement indicators.",
    }.get(camera_angle, "This camera angle may limit interpretation of some movement indicators.")
    return {
        "video": metadata,
        "sampled_frames": frames,
        "metrics": metrics,
        "pose_detection": {
            "sampled_frame_count": len(frames),
            "frames_with_pose": found_poses,
            "mean_detection_quality": (
                float(np.mean([frame["detection_quality"] for frame in frames if frame["landmarks"]]))
                if found_poses else 0.0
            ),
        },
        "limitations": [
            "Measurements use normalized 2D image coordinates and are not real-world distances.",
            "A single camera cannot recover true 3D joint positions; perspective and camera distance affect results.",
            "Occluded or low-visibility landmarks are omitted from measurements.",
            camera_note,
            "Ankle movement is reported by side; the front foot is not inferred from handedness unless the view supports reliable mapping.",
            "The pose estimator returns a single pose and cannot confirm the identity of a person in multi-athlete footage; record one clearly visible athlete.",
        ],
        "empty_reason": (
            "No body pose was detected in the sampled frames. Try a well-lit video with the athlete fully in frame."
            if not found_poses else None
        ),
    }


def process_analysis(analysis_id: str) -> None:
    db: Session = SessionLocal()
    overlay_dir = os.path.abspath(settings.PERFORMANCE_VIDEO_DIR)
    try:
        analysis = db.query(PerformanceAnalysis).filter(PerformanceAnalysis.id == analysis_id).first()
        if not analysis:
            logger.error("Analysis task references missing record %s", analysis_id)
            return
        video = db.query(VideoUpload).filter(VideoUpload.id == analysis.video_id).first()
        if not video:
            raise ValueError("The uploaded video record no longer exists.")
        video_path = _video_path(video.storage_reference)
        analysis.processing_status = "processing"
        analysis.processing_started_at = datetime.now(timezone.utc)
        analysis.error_message = None
        db.commit()

        result = analyze_video(video_path, overlay_dir, analysis.id, video.camera_angle)
        video.duration = result["video"]["duration"]
        video.frame_rate = result["video"]["frame_rate"]
        video.width = result["video"]["width"]
        video.height = result["video"]["height"]
        for frame_data in result["sampled_frames"]:
            db.add(PoseFrame(
                id=f"pf-{uuid.uuid4().hex}",
                analysis_id=analysis.id,
                timestamp=frame_data["timestamp"],
                frame_number=frame_data["frame_number"],
                detection_quality=frame_data["detection_quality"],
                landmark_data={
                    "landmarks": frame_data["landmarks"],
                    "overlay_reference": frame_data.get("overlay_reference"),
                },
            ))
        for metric_data in result["metrics"]:
            db.add(MovementMetric(
                id=f"mm-{uuid.uuid4().hex}",
                analysis_id=analysis.id,
                metric_name=metric_data["metric_name"],
                metric_value=metric_data["metric_value"] or 0.0,
                unit=metric_data["unit"],
                timestamp=metric_data["timestamp"],
                confidence=metric_data["confidence"],
                availability_status=metric_data["availability_status"],
                details=metric_data["details"],
            ))
        analysis.result = {
            "video": result["video"],
            "pose_detection": result["pose_detection"],
            "metrics": result["metrics"],
            "limitations": result["limitations"],
            "empty_reason": result["empty_reason"],
        }
        analysis.processing_status = "completed"
        analysis.processing_completed_at = datetime.now(timezone.utc)
        db.commit()
    except Exception as exc:
        db.rollback()
        logger.exception("Performance analysis %s failed.", analysis_id)
        analysis = db.query(PerformanceAnalysis).filter(PerformanceAnalysis.id == analysis_id).first()
        if analysis:
            analysis.processing_status = "failed"
            analysis.error_message = str(exc)[:1000]
            analysis.processing_completed_at = datetime.now(timezone.utc)
            db.commit()
    finally:
        db.close()


def _video_path(storage_reference: str) -> str:
    if not storage_reference or os.path.basename(storage_reference) != storage_reference:
        raise ValueError("Invalid stored video reference.")
    path = os.path.abspath(os.path.join(settings.PERFORMANCE_VIDEO_DIR, storage_reference))
    root = os.path.abspath(settings.PERFORMANCE_VIDEO_DIR)
    if os.path.commonpath((root, path)) != root or not os.path.isfile(path):
        raise FileNotFoundError("The private video file is missing.")
    return path
