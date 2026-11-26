from collections import Counter
from datetime import datetime, timedelta, timezone
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_athlete
from app.models.athlete import AthleteProfile
from app.models.analysis import MovementMetric, PerformanceAnalysis, VideoUpload
from app.models.athlete_log import MatchRecord, TrainingSession
from app.models.user import User
from app.schemas.athlete_log import (
    MatchRecordCreate,
    MatchRecordResponse,
    TrainingSessionCreate,
    TrainingSessionResponse,
)

router = APIRouter()


def _athlete_for_user(user: User, db: Session) -> AthleteProfile:
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == user.id).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete profile not found.")
    return athlete


def _format_match(record: MatchRecord) -> dict:
    innings = record.innings or []
    return {
        "id": record.id,
        "played_on": record.played_on,
        "opponent": record.opponent,
        "competition": record.competition,
        "match_format": record.match_format,
        "innings": innings,
        "runs": sum(over["runs"] for over in innings),
        "wickets": sum(over["wickets"] for over in innings),
        "boundaries": sum(over["boundaries"] for over in innings),
        "legal_balls": sum(over["legal_balls"] for over in innings),
        "visible_to_scouts": record.visible_to_scouts,
        "created_at": record.created_at,
    }


def _activity_summary(athlete_id: int, db: Session, days: int) -> dict:
    today = datetime.now(timezone.utc).date()
    start_date = today - timedelta(days=days - 1)
    training = db.query(TrainingSession).filter(
        TrainingSession.athlete_id == athlete_id,
        TrainingSession.activity_date >= start_date,
        TrainingSession.activity_date <= today,
    ).order_by(TrainingSession.activity_date.desc(), TrainingSession.created_at.desc()).all()
    matches = db.query(MatchRecord).filter(
        MatchRecord.athlete_id == athlete_id,
        MatchRecord.played_on >= start_date,
        MatchRecord.played_on <= today,
    ).order_by(MatchRecord.played_on.desc(), MatchRecord.created_at.desc()).all()
    analyses = db.query(PerformanceAnalysis, VideoUpload).join(
        VideoUpload, VideoUpload.id == PerformanceAnalysis.video_id
    ).filter(
        PerformanceAnalysis.athlete_id == athlete_id,
        PerformanceAnalysis.processing_status == "completed",
        PerformanceAnalysis.created_at >= datetime.combine(start_date, datetime.min.time(), timezone.utc),
        PerformanceAnalysis.created_at <= datetime.combine(today + timedelta(days=1), datetime.min.time(), timezone.utc),
    ).order_by(PerformanceAnalysis.created_at.desc()).all()

    events = []
    for session in training:
        events.append({
            "id": session.id,
            "activity_type": session.activity_type,
            "activity_date": session.activity_date.isoformat(),
            "title": session.title,
            "detail": f"{session.duration_minutes} min" if session.duration_minutes else session.notes or "",
        })
    for match in matches:
        formatted = _format_match(match)
        events.append({
            "id": match.id,
            "activity_type": "match",
            "activity_date": match.played_on.isoformat(),
            "title": f"Match vs {match.opponent}",
            "detail": f"{formatted['runs']}/{formatted['wickets']} · {formatted['legal_balls']} balls",
        })
    for analysis, video in analyses:
        events.append({
            "id": analysis.id,
            "activity_type": "video_review",
            "activity_date": analysis.created_at.date().isoformat(),
            "title": video.original_filename,
            "detail": "Completed video analysis",
        })
    events.sort(key=lambda event: (event["activity_date"], event["id"]), reverse=True)

    training_types = Counter(session.activity_type for session in training)
    active_days = {event["activity_date"] for event in events}
    monthly_counts = Counter(event["activity_date"][:7] for event in events)
    active_month = None
    if monthly_counts:
        active_month = max(monthly_counts.items(), key=lambda item: (item[1], item[0]))[0]

    movement_comparisons = []
    if len(analyses) >= 2 and analyses[0][1].camera_angle == analyses[1][1].camera_angle:
        earlier_analysis = analyses[1][0]
        latest_analysis = analyses[0][0]
        metric_rows = db.query(MovementMetric).filter(
            MovementMetric.analysis_id.in_([earlier_analysis.id, latest_analysis.id]),
            MovementMetric.availability_status == "available",
            MovementMetric.metric_value.isnot(None),
        ).all()
        by_analysis: dict[str, dict[str, list[MovementMetric]]] = {}
        for metric in metric_rows:
            by_analysis.setdefault(metric.analysis_id, {}).setdefault(metric.metric_name, []).append(metric)
        candidates = []
        for metric_name in set(by_analysis.get(earlier_analysis.id, {})) & set(by_analysis.get(latest_analysis.id, {})):
            before_rows = by_analysis[earlier_analysis.id][metric_name]
            after_rows = by_analysis[latest_analysis.id][metric_name]
            if before_rows[0].unit != after_rows[0].unit:
                continue
            before = sum(row.metric_value for row in before_rows) / len(before_rows)
            after = sum(row.metric_value for row in after_rows) / len(after_rows)
            candidates.append({
                "metric_name": metric_name,
                "earlier_mean": before,
                "latest_mean": after,
                "change": after - before,
                "unit": before_rows[0].unit,
                "earlier_samples": len(before_rows),
                "latest_samples": len(after_rows),
                "earlier_date": earlier_analysis.created_at.date().isoformat(),
                "latest_date": latest_analysis.created_at.date().isoformat(),
            })
        movement_comparisons = sorted(candidates, key=lambda item: item["metric_name"])

    return {
        "days": days,
        "start_date": start_date.isoformat(),
        "end_date": today.isoformat(),
        "activity_days": len(active_days),
        "training_sessions": len(training),
        "training_types": dict(training_types),
        "match_days": len({match.played_on.isoformat() for match in matches}),
        "matches": len(matches),
        "runs_recorded": sum(_format_match(match)["runs"] for match in matches),
        "video_reviews": len(analyses),
        "active_month": active_month,
        "movement_comparisons": movement_comparisons,
        "events": events,
        "matches_data": [_format_match(match) for match in matches],
    }


@router.get("/sessions", response_model=list[TrainingSessionResponse])
def list_training_sessions(
    days: int = Query(365, ge=1, le=3650),
    current_user: User = Depends(require_athlete),
    db: Session = Depends(get_db),
):
    athlete = _athlete_for_user(current_user, db)
    start_date = datetime.now(timezone.utc).date() - timedelta(days=days - 1)
    return db.query(TrainingSession).filter(
        TrainingSession.athlete_id == athlete.id,
        TrainingSession.activity_date >= start_date,
    ).order_by(TrainingSession.activity_date.desc(), TrainingSession.created_at.desc()).all()


@router.post("/sessions", response_model=TrainingSessionResponse, status_code=status.HTTP_201_CREATED)
def create_training_session(
    session_in: TrainingSessionCreate,
    current_user: User = Depends(require_athlete),
    db: Session = Depends(get_db),
):
    athlete = _athlete_for_user(current_user, db)
    today = datetime.now(timezone.utc).date()
    if session_in.activity_date > today:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Activity date cannot be in the future.")
    record = TrainingSession(
        id=f"ts-{uuid.uuid4().hex}",
        athlete_id=athlete.id,
        **session_in.model_dump(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/sessions/{session_id}", status_code=status.HTTP_200_OK)
def delete_training_session(
    session_id: str,
    current_user: User = Depends(require_athlete),
    db: Session = Depends(get_db),
):
    athlete = _athlete_for_user(current_user, db)
    record = db.query(TrainingSession).filter(
        TrainingSession.id == session_id,
        TrainingSession.athlete_id == athlete.id,
    ).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Activity record not found.")
    db.delete(record)
    db.commit()
    return {"deleted": True, "id": session_id}


@router.get("/matches", response_model=list[MatchRecordResponse])
def list_match_records(
    days: int = Query(3650, ge=1, le=36500),
    current_user: User = Depends(require_athlete),
    db: Session = Depends(get_db),
):
    athlete = _athlete_for_user(current_user, db)
    start_date = datetime.now(timezone.utc).date() - timedelta(days=days - 1)
    records = db.query(MatchRecord).filter(
        MatchRecord.athlete_id == athlete.id,
        MatchRecord.played_on >= start_date,
    ).order_by(MatchRecord.played_on.desc()).all()
    return [_format_match(record) for record in records]


@router.post("/matches", response_model=MatchRecordResponse, status_code=status.HTTP_201_CREATED)
def create_match_record(
    match_in: MatchRecordCreate,
    current_user: User = Depends(require_athlete),
    db: Session = Depends(get_db),
):
    athlete = _athlete_for_user(current_user, db)
    if match_in.played_on > datetime.now(timezone.utc).date():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Match date cannot be in the future.")
    record = MatchRecord(
        id=f"mr-{uuid.uuid4().hex}",
        athlete_id=athlete.id,
        **match_in.model_dump(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return _format_match(record)


@router.get("/summary")
def get_activity_summary(
    days: int = Query(90, ge=1, le=3650),
    current_user: User = Depends(require_athlete),
    db: Session = Depends(get_db),
):
    athlete = _athlete_for_user(current_user, db)
    return _activity_summary(athlete.id, db, days)
