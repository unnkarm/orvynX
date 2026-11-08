from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_scout
from app.api.v1.endpoints.athletes import _format_athlete_response
from app.models.athlete import AthleteProfile
from app.models.scout import ContactRequest, ScoutProfile, ScoutShortlist
from app.models.user import User
from app.schemas.scout import (
    ContactRequestCreate,
    ContactRequestResponse,
    ScoutProfileResponse,
    ScoutProfileUpdate,
    ScoutShortlistCreate,
    ScoutShortlistResponse,
)

router = APIRouter()


@router.get("/me", response_model=ScoutProfileResponse)
def get_my_scout_profile(
    current_user: User = Depends(require_scout),
    db: Session = Depends(get_db),
) -> Any:
    """Get the current authenticated scout/coach profile."""
    profile = db.query(ScoutProfile).filter(ScoutProfile.user_id == current_user.id).first()
    if not profile:
        # Create one if missing
        profile = ScoutProfile(
            user_id=current_user.id,
            designation="Talent Scout" if current_user.role == "scout" else "Coach",
            organization="",
            sports_covered=["Cricket"],
            location="India",
            experience_years=0,
            bio=f"Scout profile for {current_user.name}",
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)

    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "name": current_user.name,
        "email": current_user.email,
        "designation": profile.designation,
        "organization": profile.organization,
        "sports_covered": profile.sports_covered or ["Cricket"],
        "location": profile.location,
        "experience_years": profile.experience_years,
        "accreditations": profile.accreditations,
        "bio": profile.bio,
        "created_at": profile.created_at,
        "updated_at": profile.updated_at,
    }


@router.put("/me", response_model=ScoutProfileResponse)
def update_my_scout_profile(
    profile_in: ScoutProfileUpdate,
    current_user: User = Depends(require_scout),
    db: Session = Depends(get_db),
) -> Any:
    """Update current scout/coach profile (e.g. during onboarding or settings)."""
    profile = db.query(ScoutProfile).filter(ScoutProfile.user_id == current_user.id).first()
    if not profile:
        profile = ScoutProfile(
            user_id=current_user.id,
            designation="Talent Scout",
            sports_covered=["Cricket"],
            location="India",
        )
        db.add(profile)

    data = profile_in.model_dump(exclude_unset=True)
    for field, val in data.items():
        if hasattr(profile, field):
            setattr(profile, field, val)

    db.commit()
    db.refresh(profile)

    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "name": current_user.name,
        "email": current_user.email,
        "designation": profile.designation,
        "organization": profile.organization,
        "sports_covered": profile.sports_covered or ["Cricket"],
        "location": profile.location,
        "experience_years": profile.experience_years,
        "accreditations": profile.accreditations,
        "bio": profile.bio,
        "created_at": profile.created_at,
        "updated_at": profile.updated_at,
    }


@router.get("/shortlist", response_model=List[ScoutShortlistResponse])
def get_scout_shortlist(
    current_user: User = Depends(require_scout),
    db: Session = Depends(get_db),
) -> Any:
    """List all athletes saved on the current scout's shortlist."""
    items = db.query(ScoutShortlist).filter(ScoutShortlist.scout_user_id == current_user.id).order_by(ScoutShortlist.created_at.desc()).all()
    results = []
    for item in items:
        ath = db.query(AthleteProfile).filter(AthleteProfile.slug == item.athlete_slug).first()
        ath_dict = _format_athlete_response(ath, current_user=current_user) if ath else None
        results.append({
            "id": item.id,
            "scout_user_id": item.scout_user_id,
            "athlete_slug": item.athlete_slug,
            "notes": item.notes or "",
            "created_at": item.created_at,
            "athlete": ath_dict,
        })
    return results


@router.post("/shortlist/{athlete_slug}", response_model=ScoutShortlistResponse, status_code=status.HTTP_201_CREATED)
def add_to_shortlist(
    athlete_slug: str,
    body: ScoutShortlistCreate = None,
    current_user: User = Depends(require_scout),
    db: Session = Depends(get_db),
) -> Any:
    """Add an athlete to current scout's shortlist."""
    ath = db.query(AthleteProfile).filter(AthleteProfile.slug == athlete_slug).first()
    if not ath:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete not found")

    existing = db.query(ScoutShortlist).filter(
        ScoutShortlist.scout_user_id == current_user.id,
        ScoutShortlist.athlete_slug == athlete_slug,
    ).first()

    if existing:
        if body and body.notes is not None:
            existing.notes = body.notes
            db.commit()
            db.refresh(existing)
        return {
            "id": existing.id,
            "scout_user_id": existing.scout_user_id,
            "athlete_slug": existing.athlete_slug,
            "notes": existing.notes or "",
            "created_at": existing.created_at,
            "athlete": _format_athlete_response(ath, current_user=current_user),
        }

    notes = body.notes if body else ""
    item = ScoutShortlist(
        scout_user_id=current_user.id,
        athlete_slug=athlete_slug,
        notes=notes,
    )
    db.add(item)
    db.commit()
    db.refresh(item)

    return {
        "id": item.id,
        "scout_user_id": item.scout_user_id,
        "athlete_slug": item.athlete_slug,
        "notes": item.notes or "",
        "created_at": item.created_at,
        "athlete": _format_athlete_response(ath, current_user=current_user),
    }


@router.delete("/shortlist/{athlete_slug}", status_code=status.HTTP_200_OK)
def remove_from_shortlist(
    athlete_slug: str,
    current_user: User = Depends(require_scout),
    db: Session = Depends(get_db),
) -> Any:
    """Remove an athlete from current scout's shortlist."""
    item = db.query(ScoutShortlist).filter(
        ScoutShortlist.scout_user_id == current_user.id,
        ScoutShortlist.athlete_slug == athlete_slug,
    ).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete is not on your shortlist")

    db.delete(item)
    db.commit()
    return {"message": f"Athlete {athlete_slug} removed from shortlist"}


@router.get("/contact-requests", response_model=List[ContactRequestResponse])
def get_scout_contact_requests(
    current_user: User = Depends(require_scout),
    db: Session = Depends(get_db),
) -> Any:
    """List contact outreach requests sent by the current scout."""
    requests = db.query(ContactRequest).filter(ContactRequest.sender_user_id == current_user.id).order_by(ContactRequest.created_at.desc()).all()
    org_name = current_user.scout_profile.organization if current_user.scout_profile else None
    return [
        {
            "id": r.id,
            "sender_user_id": r.sender_user_id,
            "sender_name": current_user.name,
            "sender_organization": org_name,
            "athlete_slug": r.athlete_slug,
            "subject": r.subject,
            "message": r.message,
            "status": r.status,
            "created_at": r.created_at,
        }
        for r in requests
    ]


@router.post("/contact-requests", response_model=ContactRequestResponse, status_code=status.HTTP_201_CREATED)
def create_contact_request(
    request_in: ContactRequestCreate,
    current_user: User = Depends(require_scout),
    db: Session = Depends(get_db),
) -> Any:
    """Send a formal trial / recruitment contact request to an athlete."""
    ath = db.query(AthleteProfile).filter(AthleteProfile.slug == request_in.athlete_slug).first()
    if not ath:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete not found")

    cr = ContactRequest(
        sender_user_id=current_user.id,
        athlete_slug=request_in.athlete_slug,
        subject=request_in.subject,
        message=request_in.message,
        status="Pending",
    )
    db.add(cr)
    db.commit()
    db.refresh(cr)

    org_name = current_user.scout_profile.organization if current_user.scout_profile else None
    return {
        "id": cr.id,
        "sender_user_id": cr.sender_user_id,
        "sender_name": current_user.name,
        "sender_organization": org_name,
        "athlete_slug": cr.athlete_slug,
        "subject": cr.subject,
        "message": cr.message,
        "status": cr.status,
        "created_at": cr.created_at,
    }
