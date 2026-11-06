import os
import tempfile
import uuid
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user_optional, get_db
from app.models.analysis import VideoAnalysis
from app.models.athlete import AthleteProfile
from app.models.user import User
from app.schemas.analysis import AnalysisResponse, PoseAnalysisRequest
from app.services.cloudinary_service import cloudinary_service
from app.services.ml_service import ml_service
from app.services.vision_pipeline import vision_pipeline

router = APIRouter()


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
