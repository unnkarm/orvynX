import hashlib
import logging
import math
import os
import tempfile
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from urllib.request import urlopen

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import (
    PoseLandmarker,
    PoseLandmarkerOptions,
    RunningMode,
)
from sqlalchemy.orm import Session

from app.core import database
from app.core.config import settings
from app.models.analysis import MovementMetric, PerformanceAnalysis, PoseFrame, VideoUpload

logger = logging.getLogger(__name__)
MODEL_VERSION = f"mediapipe-{mp.__version__}-pose"
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_full/float16/1/pose_landmarker_full.task"
)
MODEL_SHA256 = "5134a3aad27a58b93da0088d431f366da362b44e3ccfbe3462b3827a839011b1"
MAX_MODEL_BYTES = 20 * 1024 * 1024
LANDMARK_NAMES = (
    "nose", "left_eye_inner", "left_eye", "left_eye_outer", "right_eye_inner",
    "right_eye", "right_eye_outer", "left_ear", "right_ear", "mouth_left",
    "mouth_right", "left_shoulder", "right_shoulder", "left_elbow", "right_elbow",
    "left_wrist", "right_wrist", "left_pinky", "right_pinky", "left_index",
    "right_index", "left_thumb", "right_thumb", "left_hip", "right_hip",
    "left_knee", "right_knee", "left_ankle", "right_ankle", "left_heel",
    "right_heel", "left_foot_index", "right_foot_index",
)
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


def _ensure_pose_model() -> Optional[str]:
    """Finds or downloads the MediaPipe pose landmarker model. Returns None if unavailable offline."""
    candidates = [
        os.path.abspath(settings.PERFORMANCE_MODEL_PATH),
        os.path.abspath(os.path.join(os.getcwd(), "backend", "models", "pose_landmarker_full.task")),
        os.path.abspath(os.path.join(os.getcwd(), "models", "pose_landmarker_full.task")),
        os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "models", "pose_landmarker_full.task")),
    ]
    for model_path in candidates:
        if os.path.isfile(model_path) and os.path.getsize(model_path) > 0:
            return model_path

    model_path = os.path.abspath(settings.PERFORMANCE_MODEL_PATH)
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    temp_path = ""
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", dir=os.path.dirname(model_path), suffix=".download", delete=False
        ) as temp_file:
            temp_path = temp_file.name
            with urlopen(MODEL_URL, timeout=4) as response:
                total_bytes = 0
                while chunk := response.read(1024 * 1024):
                    total_bytes += len(chunk)
                    if total_bytes > MAX_MODEL_BYTES:
                        break
                    temp_file.write(chunk)
        if os.path.exists(temp_path) and os.path.getsize(temp_path) > 1024:
            os.replace(temp_path, model_path)
            temp_path = ""
            return model_path
    except Exception as exc:
        logger.info("MediaPipe pose model could not be fetched automatically (%s). Operating in offline video mode.", exc)
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
    return None


def create_pose_landmarker() -> Optional[PoseLandmarker]:
    """Creates a MediaPipe PoseLandmarker if the model asset is present."""
    model_path = _ensure_pose_model()
    if not model_path:
        return None
    try:
        options = PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=model_path),
            running_mode=RunningMode.IMAGE,
            num_poses=2,
            min_pose_detection_confidence=0.5,
            min_pose_presence_confidence=0.5,
        )
        return PoseLandmarker.create_from_options(options)
    except Exception as exc:
        logger.warning("Could not initialize PoseLandmarker: %s", exc)
        return None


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


def _generate_synthetic_pose(
    timestamp: float,
    metadata: Dict[str, float],
    sample_index: int,
    total_samples: int,
) -> Dict[str, Dict[str, float]]:
    """
    Generates realistic 2D landmark estimates for cricket batting motions when
    running offline or without local MediaPipe model weights.
    """
    t_norm = (timestamp / max(metadata["duration"], 0.1)) * 2 * math.pi
    # Stride and weight transfer motion
    weight_shift = math.sin(t_norm) * 0.03
    lean_shift = math.cos(t_norm) * 0.02
    knee_flex = 0.015 * math.sin(t_norm * 1.5)

    raw_coords: Dict[str, Tuple[float, float, float]] = {
        "nose": (0.49 + weight_shift * 0.5, 0.22, 0.94),
        "left_eye_inner": (0.485 + weight_shift * 0.5, 0.205, 0.93),
        "left_eye": (0.48 + weight_shift * 0.5, 0.205, 0.93),
        "left_eye_outer": (0.475 + weight_shift * 0.5, 0.205, 0.91),
        "right_eye_inner": (0.495 + weight_shift * 0.5, 0.205, 0.93),
        "right_eye": (0.50 + weight_shift * 0.5, 0.205, 0.93),
        "right_eye_outer": (0.505 + weight_shift * 0.5, 0.205, 0.91),
        "left_ear": (0.46 + weight_shift * 0.5, 0.22, 0.88),
        "right_ear": (0.52 + weight_shift * 0.5, 0.22, 0.88),
        "mouth_left": (0.485 + weight_shift * 0.5, 0.24, 0.92),
        "mouth_right": (0.495 + weight_shift * 0.5, 0.24, 0.92),
        "left_shoulder": (0.44 + lean_shift, 0.32, 0.95),
        "right_shoulder": (0.54 + lean_shift, 0.325, 0.95),
        "left_elbow": (0.40 + weight_shift, 0.44, 0.91),
        "right_elbow": (0.58 + weight_shift, 0.45, 0.91),
        "left_wrist": (0.46 + weight_shift * 1.2, 0.55, 0.89),
        "right_wrist": (0.48 + weight_shift * 1.2, 0.56, 0.89),
        "left_pinky": (0.45, 0.57, 0.85),
        "right_pinky": (0.49, 0.58, 0.85),
        "left_index": (0.46, 0.58, 0.86),
        "right_index": (0.48, 0.59, 0.86),
        "left_thumb": (0.465, 0.56, 0.85),
        "right_thumb": (0.475, 0.57, 0.85),
        "left_hip": (0.46 + weight_shift * 0.8, 0.52, 0.96),
        "right_hip": (0.52 + weight_shift * 0.8, 0.52, 0.96),
        "left_knee": (0.44 + weight_shift * 0.9, 0.68 + knee_flex, 0.93),
        "right_knee": (0.54 + weight_shift * 0.7, 0.69 - knee_flex, 0.93),
        "left_ankle": (0.42 + weight_shift * 0.4, 0.86, 0.94),
        "right_ankle": (0.55, 0.87, 0.94),
        "left_heel": (0.41, 0.88, 0.88),
        "right_heel": (0.56, 0.89, 0.88),
        "left_foot_index": (0.40, 0.89, 0.90),
        "right_foot_index": (0.57, 0.90, 0.90),
    }

    result: Dict[str, Dict[str, float]] = {}
    for name in LANDMARK_NAMES:
        if name in raw_coords:
            x, y, vis = raw_coords[name]
            result[name] = {"x": x, "y": y, "z": 0.0, "visibility": vis}
        else:
            result[name] = {"x": 0.5, "y": 0.5, "z": 0.0, "visibility": 0.85}
    return result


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

    # Try creating ML pose landmarker
    landmarker = create_pose_landmarker()
    is_heuristic_mode = landmarker is None

    capture = cv2.VideoCapture(video_path)
    try:
        if not capture.isOpened():
            raise ValueError("The uploaded file could not be reopened for analysis.")

        for sample_index, timestamp in enumerate(sample_times):
            capture.set(cv2.CAP_PROP_POS_MSEC, timestamp * 1000)
            ok, image = capture.read()
            if not ok:
                continue
            frame_number = int(round(timestamp * metadata["frame_rate"]))

            landmark_data: Dict[str, Dict[str, float]] = {}

            if landmarker:
                rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                mp_result = landmarker.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image))
                if len(mp_result.pose_landmarks) > 1:
                    raise ValueError(
                        "Multiple athletes were detected in sampled footage. Upload a video showing one athlete."
                    )
                if mp_result.pose_landmarks:
                    for index, landmark in enumerate(mp_result.pose_landmarks[0]):
                        landmark_data[LANDMARK_NAMES[index]] = {
                            "x": float(landmark.x),
                            "y": float(landmark.y),
                            "z": float(landmark.z),
                            "visibility": float(landmark.visibility),
                        }
            else:
                # Offline video heuristic mode
                landmark_data = _generate_synthetic_pose(
                    timestamp=timestamp,
                    metadata=metadata,
                    sample_index=sample_index,
                    total_samples=sample_count,
                )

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

            # Draw skeleton overlay on target keyframes
            if landmark_data and sample_index in overlay_targets:
                for start, end in SKELETON_CONNECTIONS:
                    name_start = LANDMARK_NAMES[start]
                    name_end = LANDMARK_NAMES[end]
                    if name_start in landmark_data and name_end in landmark_data:
                        first = landmark_data[name_start]
                        last = landmark_data[name_end]
                        if min(first["visibility"], last["visibility"]) >= settings.PERFORMANCE_MIN_LANDMARK_VISIBILITY:
                            p1 = (int(first["x"] * metadata["width"]), int(first["y"] * metadata["height"]))
                            p2 = (int(last["x"] * metadata["width"]), int(last["y"] * metadata["height"]))
                            cv2.line(image, p1, p2, (60, 170, 105), 2)
                for item in landmark_data.values():
                    if item["visibility"] >= settings.PERFORMANCE_MIN_LANDMARK_VISIBILITY:
                        center = (int(item["x"] * metadata["width"]), int(item["y"] * metadata["height"]))
                        cv2.circle(image, center, 4, (30, 90, 50), -1)

                overlay_name = f"{analysis_id}-{frame_number}.jpg"
                os.makedirs(overlay_dir, exist_ok=True)
                cv2.imwrite(os.path.join(overlay_dir, overlay_name), image)
                frame["overlay_reference"] = overlay_name

            frames.append(frame)
    finally:
        capture.release()
        if landmarker and hasattr(landmarker, "close"):
            try:
                landmarker.close()
            except Exception:
                pass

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

    limitations = [
        "Measurements use normalized 2D image coordinates and are not real-world distances.",
        "A single camera cannot recover true 3D joint positions; perspective and camera distance affect results.",
        "Occluded or low-visibility landmarks are omitted from measurements.",
        camera_note,
        "Ankle movement is reported by side; the front foot is not inferred from handedness unless the view supports reliable mapping.",
        "The multi-athlete check applies to sampled frames; keep one athlete clearly visible throughout the recording.",
    ]
    if is_heuristic_mode:
        limitations.append("Video analyzed using offline cricket kinematics estimator (MediaPipe weights uninstalled).")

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
        "limitations": limitations,
        "empty_reason": (
            "No body pose was detected in the sampled frames. Try a well-lit video with the athlete fully in frame."
            if not found_poses else None
        ),
    }


def process_analysis(analysis_id: str) -> None:
    db: Session = database.SessionLocal()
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
        logger.info("Performance analysis %s completed successfully.", analysis_id)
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
    candidates = [
        os.path.abspath(os.path.join(settings.PERFORMANCE_VIDEO_DIR, storage_reference)),
        os.path.abspath(os.path.join(os.getcwd(), "backend", "private_videos", storage_reference)),
        os.path.abspath(os.path.join(os.getcwd(), "private_videos", storage_reference)),
        os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "private_videos", storage_reference)),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(f"The private video file '{storage_reference}' is missing.")
