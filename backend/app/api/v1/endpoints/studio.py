import os
import tempfile
import uuid
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_current_user_optional, get_db
from app.models.analysis import PerformanceAnalysis, VideoAnalysis, VideoUpload
from app.models.athlete import AthleteProfile
from app.models.user import User
from app.schemas.analysis import AnalysisResponse, PoseAnalysisRequest, PerformanceAnalysisResponse, VideoUploadCreate, VideoUploadResponse
from app.services.cloudinary_service import cloudinary_service
from app.services.ml_service import ml_service
from app.services.vision_pipeline import vision_pipeline

router = APIRouter()
SUPPORTED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".avi"}
MAX_VIDEO_BYTES = 100 * 1024 * 1024


def _validate_video_upload(file: UploadFile, file_bytes: bytes) -> None:
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Video filename is required.")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in SUPPORTED_VIDEO_EXTENSIONS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported video format. Use MP4, MOV, M4V or AVI.")

    mime_type = (file.content_type or "").lower()
    if mime_type and not mime_type.startswith("video/"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is not a valid video.")

    if len(file_bytes) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")
    if len(file_bytes) > MAX_VIDEO_BYTES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Video exceeds the maximum supported size of 100MB.")


def _format_analysis_response(a: VideoAnalysis) -> dict:
    return {
        "id": a.id,
        "clip": a.clip_name,
        "status": a.status,
        "summary": a.summary or {},
        "deliveries": a.deliveries or [],
        "jointLandmarks": a.joint_landmarks or {},
        "mlInsights": a.ml_insights or {},
        "created_at": a.created_at,
    }


@router.post("/videos", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_video_record(
    file: UploadFile = File(...),
    camera_angle: str = Form("side_on"),
    clip_name: Optional[str] = Form("Batting net session"),
    is_private: bool = Form(True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Create a persisted video upload record for the authenticated athlete."""
    if not current_user.athlete_profile:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only athletes can upload videos.")

    file_bytes = await file.read()
    _validate_video_upload(file, file_bytes)

    upload_res = cloudinary_service.upload_file(
        file_bytes=file_bytes,
        filename=file.filename or "session.mp4",
        folder="orvyn_batting_sessions",
        resource_type="video",
    )

    upload_id = f"vu-{uuid.uuid4().hex[:8]}"
    video = VideoUpload(
        id=upload_id,
        athlete_id=current_user.athlete_profile.id,
        storage_reference=upload_res.get("public_id") or upload_res.get("url") or upload_id,
        original_filename=file.filename or "session.mp4",
        file_size=len(file_bytes),
        camera_angle=camera_angle or "side_on",
        is_private=is_private,
        upload_status="uploaded",
        upload_metadata={"clip_name": clip_name or "Batting net session", "url": upload_res.get("url")},
    )
    db.add(video)
    db.commit()
    db.refresh(video)
    return video


router.post("/upload", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED)(upload_video_record)
router.post("/upload-video", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED)(upload_video_record)


@router.get("/videos", response_model=List[VideoUploadResponse])
def list_videos_for_athlete(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """List only videos owned by the authenticated athlete."""
    if not current_user.athlete_profile:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only athletes can access video records.")

    videos = db.query(VideoUpload).filter(VideoUpload.athlete_id == current_user.athlete_profile.id).order_by(VideoUpload.created_at.desc()).all()
    return videos


@router.get("/videos/{video_id}", response_model=VideoUploadResponse)
def get_video_record(
    video_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Fetch a specific video record only if it belongs to the current athlete."""
    record = db.query(VideoUpload).filter(VideoUpload.id == video_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")
    if current_user.athlete_profile and record.athlete_id != current_user.athlete_profile.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this video.")
    return record


@router.post("/videos/{video_id}/analyze", response_model=PerformanceAnalysisResponse, status_code=status.HTTP_201_CREATED)
def trigger_video_analysis(
    video_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Create a queued analysis job for an uploaded video."""
    video = db.query(VideoUpload).filter(VideoUpload.id == video_id).first()
    if not video:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")
    if current_user.athlete_profile and video.athlete_id != current_user.athlete_profile.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this video.")

    analysis_id = f"pa-{uuid.uuid4().hex[:8]}"
    analysis = PerformanceAnalysis(
        id=analysis_id,
        video_id=video.id,
        athlete_id=video.athlete_id,
        processing_status="queued",
        model_version="orvyn-pose-v1",
        result={"status": "queued"},
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis


@router.get("/video-analyses/{analysis_id}", response_model=PerformanceAnalysisResponse)
def get_performance_analysis(
    analysis_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Fetch a specific queued/completed analysis by ID."""
    analysis = db.query(PerformanceAnalysis).filter(PerformanceAnalysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")
    if current_user.athlete_profile and analysis.athlete_id != current_user.athlete_profile.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this analysis.")
    return analysis


@router.delete("/videos/{video_id}")
def delete_video_record(
    video_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Delete an uploaded video and associated analysis records."""
    video = db.query(VideoUpload).filter(VideoUpload.id == video_id).first()
    if not video:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")
    if current_user.athlete_profile and video.athlete_id != current_user.athlete_profile.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this video.")

    analyses = db.query(PerformanceAnalysis).filter(PerformanceAnalysis.video_id == video.id).all()
    for analysis in analyses:
        db.delete(analysis)

    try:
        storage_reference = str(video.storage_reference)
        if storage_reference and not storage_reference.startswith("http"):
            cloudinary_service.delete_file(storage_reference, resource_type="video")
    except Exception:
        pass

    db.delete(video)
    db.commit()
    return {"deleted": True, "video_id": video_id}


@router.post("/analyze", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_video(
    file: Optional[UploadFile] = File(None),
    clip_name: Optional[str] = Form("Batting net session"),
    athlete_id: Optional[int] = Form(None),
    athlete_slug: Optional[str] = Form(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> Any:
    """
    Run AI / Computer Vision + Scikit-Learn ML analysis on uploaded batting footage.
    Extracts frames using OpenCV, predicts joint landmarks with MediaPipe,
    calculates biomechanical consistency indicators, and detects outliers using Scikit-Learn.
    """
    if current_user and current_user.role != "athlete" and athlete_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only athletes can analyze videos.")

    if athlete_id is None:
        if athlete_slug:
            ath = db.query(AthleteProfile).filter(AthleteProfile.slug == athlete_slug).first()
            if ath:
                athlete_id = ath.id
        elif current_user and current_user.athlete_profile:
            athlete_id = current_user.athlete_profile.id
    video_url = None
    local_temp_path = None

    if file:
        file_bytes = await file.read()
        _validate_video_upload(file, file_bytes)
        # Upload video to Cloudinary / storage
        upload_res = cloudinary_service.upload_file(
            file_bytes=file_bytes,
            filename=file.filename or "session.mp4",
            folder="orvyn_batting_sessions",
            resource_type="video",
        )
        video_url = upload_res.get("url")

        # Create temporary file for OpenCV / MediaPipe video reader
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename or "v.mp4")[1]) as tmp:
            tmp.write(file_bytes)
            local_temp_path = tmp.name

    try:
        # Step 1: Computer Vision (OpenCV + MediaPipe) Pose & Delivery Extraction
        vision_result = vision_pipeline.analyze_deliveries(
            video_path=local_temp_path,
            clip_name=clip_name or "Batting net session",
        )

        raw_deliveries = vision_result.get("deliveries", [])
        joint_landmarks = vision_result.get("joint_landmarks", {})

        # Step 2: Machine Learning (Scikit-Learn) Outlier Detection & Consistency Scoring
        enriched_deliveries, summary, ml_insights = ml_service.process_session(raw_deliveries)
        summary["clip"] = clip_name or "Batting net session"

        # Step 3: Persist Analysis in DB
        analysis_id = f"va-{uuid.uuid4().hex[:8]}"
        record = VideoAnalysis(
            id=analysis_id,
            athlete_id=athlete_id,
            clip_name=clip_name or "Batting net session",
            video_url=video_url,
            status="completed",
            deliveries=enriched_deliveries,
            summary=summary,
            joint_landmarks=joint_landmarks,
            ml_insights=ml_insights,
        )
        db.add(record)
        db.commit()
        db.refresh(record)

        return _format_analysis_response(record)

    finally:
        # Clean up temporary video file
        if local_temp_path and os.path.exists(local_temp_path):
            try:
                os.remove(local_temp_path)
            except Exception:
                pass


@router.post("/analyze-json", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
def analyze_video_json(
    req: PoseAnalysisRequest,
    db: Session = Depends(get_db),
) -> Any:
    """
    JSON endpoint to trigger vision & ML analysis on an existing or demo video clip.
    """
    vision_result = vision_pipeline.analyze_deliveries(
        video_path=None,
        clip_name=req.clip_name or "Batting net session",
    )
    raw_deliveries = vision_result.get("deliveries", [])
    joint_landmarks = vision_result.get("joint_landmarks", {})

    enriched_deliveries, summary, ml_insights = ml_service.process_session(raw_deliveries)
    summary["clip"] = req.clip_name or "Batting net session"

    analysis_id = f"va-{uuid.uuid4().hex[:8]}"
    record = VideoAnalysis(
        id=analysis_id,
        athlete_id=req.athlete_id,
        clip_name=req.clip_name or "Batting net session",
        video_url=req.video_url,
        status="completed",
        deliveries=enriched_deliveries,
        summary=summary,
        joint_landmarks=joint_landmarks,
        ml_insights=ml_insights,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return _format_analysis_response(record)


@router.get("/analyses/{id}", response_model=AnalysisResponse)
def get_analysis_by_id(id: str, db: Session = Depends(get_db)) -> Any:
    """Retrieve a completed analysis report by ID."""
    record = db.query(VideoAnalysis).filter(VideoAnalysis.id == id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis report not found")
    return _format_analysis_response(record)


@router.get("/demo-report", response_model=AnalysisResponse)
def get_demo_report() -> Any:
    """
    Returns an immediate demo analysis report matching the UI specifications
    with MediaPipe landmarks and Scikit-Learn outlier metrics.
    """
    vision_result = vision_pipeline.analyze_deliveries(clip_name="Sample net session (demo data)")
    raw_deliveries = vision_result.get("deliveries", [])
    joint_landmarks = vision_result.get("joint_landmarks", {})
    enriched_deliveries, summary, ml_insights = ml_service.process_session(raw_deliveries)
    summary["clip"] = "Sample net session (demo data)"

    return {
        "id": "demo-report-01",
        "clip": "Sample net session (demo data)",
        "status": "completed",
        "summary": summary,
        "deliveries": enriched_deliveries,
        "jointLandmarks": joint_landmarks,
        "mlInsights": ml_insights,
        "created_at": None,
    }
