import logging
import os
import tempfile
import uuid
from typing import Any, Dict, List

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.config import settings
from app.models.analysis import MovementMetric, PerformanceAnalysis, PoseFrame, VideoUpload
from app.models.athlete import AthleteProfile
from app.models.user import User
from app.schemas.analysis import PerformanceAnalysisResponse, VideoUploadResponse
from app.services.performance_pipeline import MODEL_VERSION, _video_path, inspect_video, process_analysis

logger = logging.getLogger(__name__)
router = APIRouter()

SUPPORTED_VIDEO_TYPES = {
    ".mp4": {"video/mp4"},
    ".mov": {"video/quicktime", "video/mov"},
    ".m4v": {"video/x-m4v", "video/mp4"},
    ".avi": {"video/x-msvideo", "video/avi"},
}
CHUNK_SIZE = 1024 * 1024


def _require_athlete(user: User, db: Session) -> AthleteProfile:
    if user.role != "athlete":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Performance videos are available only to athlete accounts.",
        )
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == user.id).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Athlete profile not found.")
    return athlete


def _owned_video(video_id: str, user: User, db: Session) -> VideoUpload:
    video = db.query(VideoUpload).filter(VideoUpload.id == video_id).first()
    if not video:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found.")
    athlete = _require_athlete(user, db)
    if video.athlete_id != athlete.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found.")
    return video


def _format_video(video: VideoUpload, db: Session) -> Dict[str, Any]:
    analysis = db.query(PerformanceAnalysis).filter(
        PerformanceAnalysis.video_id == video.id
    ).first()
    return {
        "id": video.id,
        "athlete_id": video.athlete_id,
        "original_filename": video.original_filename,
        "camera_angle": video.camera_angle,
        "upload_status": video.upload_status,
        "file_size": video.file_size,
        "duration": video.duration,
        "frame_rate": video.frame_rate,
        "width": video.width,
        "height": video.height,
        "created_at": video.created_at,
        "latest_analysis_id": analysis.id if analysis else None,
        "latest_analysis_status": analysis.processing_status if analysis else None,
    }


def _format_analysis(analysis: PerformanceAnalysis, db: Session) -> Dict[str, Any]:
    frames = db.query(PoseFrame).filter(
        PoseFrame.analysis_id == analysis.id
    ).order_by(PoseFrame.timestamp.asc()).all()
    metrics = db.query(MovementMetric).filter(
        MovementMetric.analysis_id == analysis.id
    ).order_by(MovementMetric.metric_name, MovementMetric.timestamp).all()
    return {
        "id": analysis.id,
        "video_id": analysis.video_id,
        "athlete_id": analysis.athlete_id,
        "processing_status": analysis.processing_status,
        "model_version": analysis.model_version,
        "result": analysis.result or {},
        "landmarks": analysis.landmarks or {},
        "error_message": analysis.error_message,
        "created_at": analysis.created_at,
        "frames": [
            {
                "id": frame.id,
                "timestamp": frame.timestamp,
                "frame_number": frame.frame_number,
                "detection_quality": frame.detection_quality,
                "has_pose": bool((frame.landmark_data or {}).get("landmarks")),
                "has_visualization": bool((frame.landmark_data or {}).get("overlay_reference")),
            }
            for frame in frames
        ],
        "metrics": [
            {
                "metric_name": metric.metric_name,
                "metric_value": metric.metric_value if metric.availability_status == "available" else None,
                "unit": metric.unit,
                "timestamp": metric.timestamp,
                "frame_number": (metric.details or {}).get("frame_number"),
                "confidence": metric.confidence,
                "availability_status": metric.availability_status,
                "details": metric.details or {},
            }
            for metric in metrics
        ],
    }


@router.post("/videos", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED)
@router.post("/upload", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
async def upload_video(
    file: UploadFile = File(...),
    camera_angle: str = Form("side_on"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    athlete = _require_athlete(current_user, db)
    if camera_angle not in {"side_on", "front_on", "other"}:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Choose side_on, front_on, or other.")
    filename = (file.filename or "").replace("\\", "/").split("/")[-1]
    ext = os.path.splitext(filename)[1].lower()
    if ext not in SUPPORTED_VIDEO_TYPES or file.content_type not in SUPPORTED_VIDEO_TYPES[ext]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported video type. Upload an MP4, MOV, M4V, or AVI file with a matching video MIME type.",
        )
    if not filename or len(filename) > 255:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Video filename is invalid.")

    private_dir = os.path.abspath(settings.PERFORMANCE_VIDEO_DIR)
    os.makedirs(private_dir, exist_ok=True)
    video_id = f"vu-{uuid.uuid4().hex}"
    storage_reference = f"{video_id}{ext}"
    final_path = os.path.join(private_dir, storage_reference)
    persisted = False
    temp_path = ""
    byte_count = 0
    try:
        with tempfile.NamedTemporaryFile(mode="wb", dir=private_dir, suffix=".upload", delete=False) as temp:
            temp_path = temp.name
            while chunk := await file.read(CHUNK_SIZE):
                byte_count += len(chunk)
                if byte_count > settings.PERFORMANCE_MAX_VIDEO_BYTES:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"Video exceeds the {settings.PERFORMANCE_MAX_VIDEO_BYTES // (1024 * 1024)}MB size limit.",
                    )
                temp.write(chunk)
        if byte_count == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded video is empty.")
        metadata = inspect_video(temp_path)
        os.replace(temp_path, final_path)
        temp_path = ""
        video = VideoUpload(
            id=video_id,
            athlete_id=athlete.id,
            storage_reference=storage_reference,
            original_filename=filename,
            file_size=byte_count,
            duration=metadata["duration"],
            frame_rate=metadata["frame_rate"],
            width=int(metadata["width"]),
            height=int(metadata["height"]),
            camera_angle=camera_angle,
            upload_status="uploaded",
            is_private=True,
            upload_metadata={
                "storage": "private_local",
                "frame_count": metadata["frame_count"],
                "content_type": file.content_type,
            },
        )
        db.add(video)
        db.commit()
        persisted = True
        db.refresh(video)
        return _format_video(video, db)
    except HTTPException:
        raise
    except (ValueError, OSError) as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        logger.exception("Could not save an uploaded Performance Studio video.")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not save the uploaded video.")
    finally:
        await file.close()
        for path in (temp_path, "" if persisted else final_path):
            if path and os.path.exists(path):
                os.remove(path)


@router.get("/videos", response_model=List[VideoUploadResponse])
def list_videos(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Any:
    athlete = _require_athlete(current_user, db)
    videos = db.query(VideoUpload).filter(
        VideoUpload.athlete_id == athlete.id
    ).order_by(VideoUpload.created_at.desc()).all()
    return [_format_video(video, db) for video in videos]


@router.get("/videos/{video_id}", response_model=VideoUploadResponse)
def get_video(video_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Any:
    return _format_video(_owned_video(video_id, current_user, db), db)


@router.get("/videos/{video_id}/file")
def get_video_file(video_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> FileResponse:
    video = _owned_video(video_id, current_user, db)
    try:
        path = _video_path(video.storage_reference)
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stored video is unavailable.") from exc
    return FileResponse(path, media_type=(video.upload_metadata or {}).get("content_type", "video/mp4"), filename=video.original_filename)


@router.post(
    "/videos/{video_id}/analyze",
    response_model=PerformanceAnalysisResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def start_analysis(
    video_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    video = _owned_video(video_id, current_user, db)
    analysis = db.query(PerformanceAnalysis).filter(PerformanceAnalysis.video_id == video.id).first()
    should_schedule = analysis is None or analysis.processing_status == "failed"
    if analysis is None:
        analysis = PerformanceAnalysis(
            id=f"pa-{uuid.uuid4().hex}",
            video_id=video.id,
            athlete_id=video.athlete_id,
            processing_status="queued",
            model_version=MODEL_VERSION,
            result={"status": "queued"},
        )
        db.add(analysis)
    elif analysis.processing_status == "failed":
        db.query(PoseFrame).filter(PoseFrame.analysis_id == analysis.id).delete()
        db.query(MovementMetric).filter(MovementMetric.analysis_id == analysis.id).delete()
        analysis.processing_status = "queued"
        analysis.processing_started_at = None
        analysis.processing_completed_at = None
        analysis.error_message = None
        analysis.result = {"status": "queued"}
    db.commit()
    db.refresh(analysis)
    if should_schedule:
        background_tasks.add_task(process_analysis, analysis.id)
    return _format_analysis(analysis, db)


@router.get("/video-analyses/{analysis_id}", response_model=PerformanceAnalysisResponse)
def get_analysis(analysis_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Any:
    analysis = db.query(PerformanceAnalysis).filter(PerformanceAnalysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found.")
    athlete = _require_athlete(current_user, db)
    if analysis.athlete_id != athlete.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found.")
    return _format_analysis(analysis, db)


@router.get("/video-analyses/{analysis_id}/frames/{frame_id}")
def get_annotated_frame(
    analysis_id: str,
    frame_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    analysis = db.query(PerformanceAnalysis).filter(PerformanceAnalysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found.")
    athlete = _require_athlete(current_user, db)
    if analysis.athlete_id != athlete.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found.")
    frame = db.query(PoseFrame).filter(
        PoseFrame.id == frame_id,
        PoseFrame.analysis_id == analysis.id,
    ).first()
    overlay = (frame.landmark_data or {}).get("overlay_reference") if frame else None
    if not overlay or os.path.basename(overlay) != overlay:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Annotated frame not found.")
    path = os.path.abspath(os.path.join(settings.PERFORMANCE_VIDEO_DIR, overlay))
    if os.path.commonpath((os.path.abspath(settings.PERFORMANCE_VIDEO_DIR), path)) != os.path.abspath(settings.PERFORMANCE_VIDEO_DIR) or not os.path.isfile(path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Annotated frame not found.")
    return FileResponse(path, media_type="image/jpeg")


@router.delete("/videos/{video_id}", status_code=status.HTTP_200_OK)
def delete_video(video_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Any:
    video = _owned_video(video_id, current_user, db)
    video_path = _video_path(video.storage_reference)
    overlays = []
    for analysis in db.query(PerformanceAnalysis).filter(PerformanceAnalysis.video_id == video.id).all():
        for frame in analysis.pose_frames:
            reference = (frame.landmark_data or {}).get("overlay_reference")
            if reference and os.path.basename(reference) == reference:
                overlays.append(os.path.join(settings.PERFORMANCE_VIDEO_DIR, reference))
    db.delete(video)
    db.commit()
    for path in [video_path, *overlays]:
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            logger.exception("Unable to remove a private performance video artifact after deleting its database record.")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Video data was deleted, but a stored media file could not be removed.")
    return {"deleted": True, "video_id": video_id}
