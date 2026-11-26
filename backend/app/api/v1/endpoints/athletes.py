from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, or_
from sqlalchemy.orm import Session, selectinload

from app.api.deps import check_athlete_ownership, get_current_user, get_current_user_optional, get_db, require_athlete
from app.models.analysis import VideoAnalysis
from app.models.athlete import Achievement, AthleteMedia, AthleteProfile, CareerEntry
from app.models.athlete_log import MatchRecord
from app.models.scout import ContactRequest
from app.models.user import User
from app.schemas.scout import ContactRequestResponse, ContactRequestUpdate
from app.schemas.athlete import (
    AchievementCreate,
    AchievementSchema,
    AchievementUpdate,
    AthleteCreate,
    AthleteMediaCreate,
    AthleteMediaSchema,
    AthleteResponse,
    AthleteStatsSchema,
    AthleteStatsUpdate,
    AthleteUpdate,
    CareerEntryCreate,
    CareerEntrySchema,
    CareerEntryUpdate,
)

router = APIRouter()


def _calculate_completion(a: AthleteProfile) -> int:
    """Calculates profile completion percentage dynamically from real saved fields."""
    pct = 0
    # 1. Basic Identity (20%)
    basic_score = 0
    if a.name and a.location:
        basic_score += 10
    if a.bio and len(a.bio.strip()) > 10:
        basic_score += 5
    if a.avatar_url:
        basic_score += 5
    pct += basic_score

    # 2. Sporting Identity (20%)
    sport_score = 0
    if a.role and a.batting_style and a.bowling_style:
        sport_score += 10
    if a.level and a.primary_format:
        sport_score += 5
    if a.current_team or (a.teams and len(a.teams) > 0):
        sport_score += 5
    pct += sport_score

    # 3. Statistics (20%)
    if a.matches and a.matches > 0:
        pct += 20
    elif (a.runs and a.runs > 0) or (a.wickets and a.wickets > 0):
        pct += 10

    # 4. Career History (20%)
    if a.career and len(a.career) > 0:
        pct += 20

    # 5. Achievements & Media (20%)
    extra_score = 0
    if a.achievements and len(a.achievements) > 0:
        extra_score += 10
    if (a.media and len(a.media) > 0) or a.avatar_url:
        extra_score += 10
    pct += extra_score

    return min(100, pct)


def _format_athlete_response(a: AthleteProfile, current_user: Optional[User] = None) -> dict:
    """Helper to convert AthleteProfile model into dict matching AthleteResponse, respecting privacy."""
    is_owner = current_user is not None and (
        current_user.id == a.user_id or current_user.role == "admin"
    )

    # Privacy enforcement for public visitors
    display_dob = a.date_of_birth if (is_owner or a.show_dob) else None
    display_age = a.age if (is_owner or a.show_age) else None
    can_view_shared_match_dates = current_user is not None and current_user.role in [
        "scout", "coach", "organization", "admin"
    ]
    shared_match_date = (
        max(
            (record.played_on for record in a.match_records if record.visible_to_scouts),
            default=None,
        )
        if can_view_shared_match_dates
        else None
    )

    # Filter media items
    media_list = []
    if a.media:
        for m in a.media:
            if is_owner or m.is_public:
                media_list.append({
                    "id": m.id,
                    "mediaType": m.media_type,
                    "category": m.category,
                    "url": m.url,
                    "title": m.title,
                    "description": m.description,
                    "isPublic": m.is_public,
                    "createdAt": m.created_at,
                })

    # Analyses list
    analyses_list = []
    if a.analyses and is_owner:
        for va in a.analyses:
            analyses_list.append({
                "id": va.id,
                "clipName": va.clip_name,
                "videoUrl": va.video_url,
                "status": va.status,
                "summary": va.summary or {},
                "deliveries": va.deliveries or [],
                "mlInsights": va.ml_insights or {},
                "createdAt": va.created_at,
            })

    return {
        "id": a.id,
        "userId": a.user_id,
        "slug": a.slug,
        "name": a.name,
        "avatarUrl": a.avatar_url,
        "location": a.location,
        "dateOfBirth": display_dob,
        "age": display_age if display_age is not None else 0,
        "ageCategory": a.age_category,
        "gender": a.gender,
        "showAge": a.show_age,
        "showDob": a.show_dob,
        "visibility": a.visibility,
        "openToOpportunities": a.open_to_opportunities,
        "recentMatchDate": shared_match_date.isoformat() if shared_match_date else None,
        "bio": a.bio or "",
        "primarySport": a.primary_sport or "Cricket",
        "level": a.level,
        "currentTeam": a.current_team,
        "role": a.role,
        "battingStyle": a.batting_style,
        "bowlingStyle": a.bowling_style,
        "primaryFormat": a.primary_format or "T20",
        "yearsOfExperience": a.years_of_experience or 0,
        "preferredPosition": a.preferred_position,
        "teams": a.teams or [],
        "tournaments": a.tournaments or [],
        "stats": {
            "matches": a.matches or 0,
            "runs": a.runs or 0,
            "battingAvg": a.batting_avg or 0.0,
            "strikeRate": a.strike_rate or 0.0,
            "highestScore": a.highest_score,
            "wickets": a.wickets or 0,
            "bowlingAvg": a.bowling_avg or 0.0,
            "economy": a.economy or 0.0,
            "bestBowling": a.best_bowling,
            "catches": a.catches or 0,
            "stumpings": a.stumpings or 0,
            "statsSource": a.stats_source or "Self-reported",
            "statsVerified": a.stats_verified or False,
        },
        "career": [
            {
                "id": c.id,
                "team": c.team,
                "kind": c.kind,
                "role_in_team": c.role_in_team,
                "roleInTeam": c.role_in_team,
                "from_year": c.from_year,
                "from": c.from_year,
                "to_year": c.to_year,
                "to": c.to_year,
                "note": c.note,
                "created_at": c.created_at,
            }
            for c in a.career
        ],
        "achievements": [
            {
                "id": ach.id,
                "title": ach.title,
                "description": ach.description,
                "category": ach.category,
                "year": ach.year,
                "issuer": ach.issuer,
                "verified": ach.verified,
                "certificate_url": ach.certificate_url,
                "certificateUrl": ach.certificate_url,
                "created_at": ach.created_at,
            }
            for ach in a.achievements
        ],
        "media": media_list,
        "analyses": analyses_list,
        "completionPercentage": _calculate_completion(a),
        "isOwner": is_owner,
        "followers": a.followers or 0,
    }


# -------------------------------------------------------------------------
# Current Authenticated Athlete Profile Endpoints (/me)
# -------------------------------------------------------------------------

@router.get("/me", response_model=AthleteResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get the current authenticated user's athlete profile."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Athlete profile not found for the current user.",
        )
    return _format_athlete_response(athlete, current_user=current_user)


@router.put("/me", response_model=AthleteResponse)
@router.patch("/me", response_model=AthleteResponse)
def update_my_profile(
    athlete_in: AthleteUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Update the current authenticated user's athlete profile."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Athlete profile not found. Create one first.",
        )

    return _apply_athlete_updates(athlete, athlete_in, db, current_user)


@router.put("/me/statistics", response_model=AthleteResponse)
def update_my_statistics(
    stats_in: AthleteStatsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Update statistics on the current user's profile."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete profile not found.")

    data = stats_in.model_dump(exclude_unset=True)
    if "matches" in data and data["matches"] is not None: athlete.matches = data["matches"]
    if "runs" in data and data["runs"] is not None: athlete.runs = data["runs"]
    if "battingAvg" in data or "batting_avg" in data:
        athlete.batting_avg = data.get("battingAvg", data.get("batting_avg"))
    if "strikeRate" in data or "strike_rate" in data:
        athlete.strike_rate = data.get("strikeRate", data.get("strike_rate"))
    if "highestScore" in data or "highest_score" in data:
        athlete.highest_score = str(data.get("highestScore", data.get("highest_score", "")))
    if "wickets" in data and data["wickets"] is not None: athlete.wickets = data["wickets"]
    if "bowlingAvg" in data or "bowling_avg" in data:
        athlete.bowling_avg = data.get("bowlingAvg", data.get("bowling_avg"))
    if "economy" in data and data["economy"] is not None: athlete.economy = data["economy"]
    if "bestBowling" in data or "best_bowling" in data:
        athlete.best_bowling = str(data.get("bestBowling", data.get("best_bowling", "")))
    if "catches" in data and data["catches"] is not None: athlete.catches = data["catches"]
    if "stumpings" in data and data["stumpings"] is not None: athlete.stumpings = data["stumpings"]
    if "statsSource" in data or "stats_source" in data:
        athlete.stats_source = data.get("statsSource", data.get("stats_source"))

    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete, current_user=current_user)


@router.post("/me/achievements", response_model=AthleteResponse)
def add_my_achievement(
    ach_in: AchievementCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Add an achievement or certification to current user's profile."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete profile not found.")

    ach = Achievement(
        athlete_id=athlete.id,
        title=ach_in.title,
        description=ach_in.description,
        category=ach_in.category or "Tournament participation",
        year=ach_in.year,
        issuer=ach_in.issuer,
        verified=ach_in.verified,
        certificate_url=ach_in.certificate_url,
    )
    db.add(ach)
    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete, current_user=current_user)


@router.post("/{slug}/achievements", response_model=AthleteResponse)
def add_achievement_by_slug(
    slug: str,
    ach_in: AchievementCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Add an achievement or certification to an athlete profile by slug (owner only)."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.slug == slug).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete not found.")

    check_athlete_ownership(athlete, current_user)

    ach = Achievement(
        athlete_id=athlete.id,
        title=ach_in.title,
        description=ach_in.description,
        category=ach_in.category or "Tournament participation",
        year=ach_in.year,
        issuer=ach_in.issuer,
        verified=ach_in.verified,
        certificate_url=ach_in.certificate_url,
    )
    db.add(ach)
    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete, current_user=current_user)


@router.get("/me/contact-requests", response_model=List[ContactRequestResponse])
def get_my_contact_requests(
    current_user: User = Depends(require_athlete),
    db: Session = Depends(get_db),
) -> Any:
    """List contact outreach requests received from scouts/coaches."""
    if not current_user.athlete_profile:
        return []
    slug = current_user.athlete_profile.slug
    requests = db.query(ContactRequest).filter(ContactRequest.athlete_slug == slug).order_by(ContactRequest.created_at.desc()).all()
    results = []
    for r in requests:
        sender = db.query(User).filter(User.id == r.sender_user_id).first()
        org_name = sender.scout_profile.organization if sender and sender.scout_profile else None
        results.append({
            "id": r.id,
            "sender_user_id": r.sender_user_id,
            "sender_name": sender.name if sender else "Scout",
            "sender_organization": org_name,
            "athlete_slug": r.athlete_slug,
            "subject": r.subject,
            "message": r.message,
            "status": r.status,
            "created_at": r.created_at,
        })
    return results


@router.patch("/me/contact-requests/{request_id}", response_model=ContactRequestResponse)
def update_contact_request_status(
    request_id: int,
    status_update: ContactRequestUpdate,
    current_user: User = Depends(require_athlete),
    db: Session = Depends(get_db),
) -> Any:
    """Accept or decline a contact request received from a scout."""
    if not current_user.athlete_profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete profile not found")
    slug = current_user.athlete_profile.slug
    cr = db.query(ContactRequest).filter(ContactRequest.id == request_id).first()
    if not cr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact request not found")
    if cr.athlete_slug != slug:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update another athlete's contact request.",
        )

    cr.status = status_update.status
    db.commit()
    db.refresh(cr)

    sender = db.query(User).filter(User.id == cr.sender_user_id).first()
    org_name = sender.scout_profile.organization if sender and sender.scout_profile else None
    return {
        "id": cr.id,
        "sender_user_id": cr.sender_user_id,
        "sender_name": sender.name if sender else "Scout",
        "sender_organization": org_name,
        "athlete_slug": cr.athlete_slug,
        "subject": cr.subject,
        "message": cr.message,
        "status": cr.status,
        "created_at": cr.created_at,
    }


@router.put("/me/achievements/{ach_id}", response_model=AthleteResponse)
def edit_my_achievement(
    ach_id: int,
    ach_in: AchievementUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Edit an achievement on current user's profile."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete profile not found.")

    ach = db.query(Achievement).filter(Achievement.id == ach_id, Achievement.athlete_id == athlete.id).first()
    if not ach:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Achievement not found.")

    data = ach_in.model_dump(exclude_unset=True)
    for field, val in data.items():
        if hasattr(ach, field):
            setattr(ach, field, val)

    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete, current_user=current_user)


@router.delete("/me/achievements/{ach_id}", response_model=AthleteResponse)
def delete_my_achievement(
    ach_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Delete an achievement from current user's profile."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete profile not found.")

    ach = db.query(Achievement).filter(Achievement.id == ach_id, Achievement.athlete_id == athlete.id).first()
    if not ach:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Achievement not found.")

    db.delete(ach)
    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete, current_user=current_user)


@router.post("/me/career", response_model=AthleteResponse)
def add_my_career_entry(
    career_in: CareerEntryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Add a club/team career entry to current user's profile."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete profile not found.")

    entry = CareerEntry(
        athlete_id=athlete.id,
        team=career_in.team,
        kind=career_in.kind,
        role_in_team=career_in.role_in_team,
        from_year=career_in.from_year,
        to_year=str(career_in.to_year),
        note=career_in.note,
    )
    db.add(entry)
    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete, current_user=current_user)


@router.put("/me/career/{entry_id}", response_model=AthleteResponse)
def edit_my_career_entry(
    entry_id: int,
    career_in: CareerEntryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Edit a club/team career entry."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete profile not found.")

    entry = db.query(CareerEntry).filter(CareerEntry.id == entry_id, CareerEntry.athlete_id == athlete.id).first()
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career entry not found.")

    data = career_in.model_dump(exclude_unset=True)
    if "team" in data and data["team"]: entry.team = data["team"]
    if "kind" in data and data["kind"]: entry.kind = data["kind"]
    if "role_in_team" in data: entry.role_in_team = data["role_in_team"]
    if "from_year" in data and data["from_year"]: entry.from_year = data["from_year"]
    if "to_year" in data and data["to_year"]: entry.to_year = str(data["to_year"])
    if "note" in data: entry.note = data["note"]

    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete, current_user=current_user)


@router.delete("/me/career/{entry_id}", response_model=AthleteResponse)
def delete_my_career_entry(
    entry_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Delete a club/team career entry."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete profile not found.")

    entry = db.query(CareerEntry).filter(CareerEntry.id == entry_id, CareerEntry.athlete_id == athlete.id).first()
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career entry not found.")

    db.delete(entry)
    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete, current_user=current_user)


@router.post("/me/media", response_model=AthleteResponse)
def add_my_media(
    media_in: AthleteMediaCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Add a media upload (photo, video highlight) to current user's profile."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete profile not found.")

    media_item = AthleteMedia(
        athlete_id=athlete.id,
        media_type=media_in.mediaType,
        category=media_in.category,
        url=media_in.url,
        title=media_in.title,
        description=media_in.description,
        is_public=media_in.isPublic,
    )
    db.add(media_item)

    # If it's a profile photo, also update avatar_url
    if media_in.category == "profile_photo":
        athlete.avatar_url = media_in.url

    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete, current_user=current_user)


@router.delete("/me/media/{media_id}", response_model=AthleteResponse)
def delete_my_media(
    media_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Delete a media upload from current user's profile."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete profile not found.")

    media_item = db.query(AthleteMedia).filter(AthleteMedia.id == media_id, AthleteMedia.athlete_id == athlete.id).first()
    if not media_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media item not found.")

    if athlete.avatar_url == media_item.url:
        athlete.avatar_url = None

    db.delete(media_item)
    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete, current_user=current_user)


# -------------------------------------------------------------------------
# Public & Directory Endpoints
# -------------------------------------------------------------------------

@router.get("/", response_model=List[AthleteResponse])
def list_athletes(
    q: Optional[str] = Query(None, description="Search term for name or location"),
    role: Optional[str] = Query(None, description="Primary role filter (e.g. Batter, Bowler)"),
    batting: Optional[str] = Query(None, description="Batting style"),
    bowling: Optional[str] = Query(None, description="Bowling style"),
    age: Optional[str] = Query(None, description="Age category"),
    level: Optional[str] = Query(None, description="Playing level"),
    tournament: Optional[str] = Query(None, description="Tournament name"),
    minRuns: Optional[int] = Query(None, description="Minimum career runs"),
    minWickets: Optional[int] = Query(None, description="Minimum career wickets"),
    verifiedOnly: bool = Query(False, description="Filter for athletes with verified achievements"),
    sort: str = Query("runs", description="Sort by field: runs, battingAvg, strikeRate, wickets, followers"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> Any:
    """Search, filter, and sort public athlete profiles."""
    query = db.query(AthleteProfile)
    if current_user and current_user.role in ["scout", "coach", "organization", "admin"]:
        query = query.options(selectinload(AthleteProfile.match_records))

    # Private profiles are never discoverable. Evaluator accounts also see scouts-only profiles.
    if not current_user:
        query = query.filter(AthleteProfile.visibility == "public")
    elif current_user.role in ["scout", "coach", "organization", "admin"]:
        query = query.filter(AthleteProfile.visibility.in_(["public", "scouts_only"]))
    else:
        query = query.filter(or_(AthleteProfile.visibility == "public", AthleteProfile.user_id == current_user.id))

    if q and q.strip():
        term = f"%{q.strip().lower()}%"
        query = query.filter(
            or_(
                AthleteProfile.name.ilike(term),
                AthleteProfile.location.ilike(term),
                AthleteProfile.slug.ilike(term),
            )
        )

    if role:
        query = query.filter(AthleteProfile.role == role)
    if batting:
        query = query.filter(AthleteProfile.batting_style == batting)
    if bowling:
        query = query.filter(AthleteProfile.bowling_style == bowling)
    if age:
        query = query.filter(AthleteProfile.age_category == age)
    if level:
        query = query.filter(AthleteProfile.level == level)
    if minRuns is not None:
        query = query.filter(AthleteProfile.runs >= minRuns)
    if minWickets is not None:
        query = query.filter(AthleteProfile.wickets >= minWickets)

    sort_column_map = {
        "runs": AthleteProfile.runs,
        "battingAvg": AthleteProfile.batting_avg,
        "strikeRate": AthleteProfile.strike_rate,
        "wickets": AthleteProfile.wickets,
        "followers": AthleteProfile.followers,
    }
    col = sort_column_map.get(sort, AthleteProfile.runs)
    query = query.order_by(desc(col))

    athletes = query.all()

    if tournament:
        athletes = [a for a in athletes if a.tournaments and tournament in a.tournaments]
    if verifiedOnly:
        athletes = [a for a in athletes if any(ach.verified for ach in a.achievements)]

    return [_format_athlete_response(a, current_user=current_user) for a in athletes]


@router.get("/{slug}", response_model=AthleteResponse)
def get_athlete(
    slug: str,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> Any:
    """Get an athlete profile by their unique slug, enforcing privacy rules."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.slug == slug).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete not found")

    is_owner = current_user is not None and (current_user.id == athlete.user_id or current_user.role == "admin")

    # Visibility rules
    if not is_owner:
        if athlete.visibility == "private":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This profile is private.")
        if athlete.visibility == "scouts_only":
            if not current_user or current_user.role not in ["scout", "coach", "organization", "admin"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="This profile is visible only to verified coaches and scouts.",
                )

    return _format_athlete_response(athlete, current_user=current_user)


@router.post("/", response_model=AthleteResponse, status_code=status.HTTP_201_CREATED)
def create_athlete(
    athlete_in: AthleteCreate,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> Any:
    """Create an athlete profile."""
    # Check slug collision
    slug = athlete_in.slug.lower().strip()
    existing = db.query(AthleteProfile).filter(AthleteProfile.slug == slug).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"An athlete with handle '{slug}' already exists. Choose a different one.",
        )

    # Check if current user already has a profile
    if current_user:
        user_profile = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
        if user_profile:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You already have an athlete profile linked to your account.",
            )

    profile = AthleteProfile(
        user_id=current_user.id if current_user else None,
        slug=slug,
        name=athlete_in.name,
        avatar_url=athlete_in.avatarUrl,
        location=athlete_in.location,
        date_of_birth=athlete_in.dateOfBirth,
        age=athlete_in.age,
        age_category=athlete_in.ageCategory,
        gender=athlete_in.gender,
        show_age=athlete_in.showAge,
        show_dob=athlete_in.showDob,
        visibility=athlete_in.visibility or "public",
        open_to_opportunities=athlete_in.openToOpportunities or False,
        bio=athlete_in.bio or "",
        primary_sport=athlete_in.primarySport or "Cricket",
        level=athlete_in.level,
        current_team=athlete_in.currentTeam,
        role=athlete_in.role,
        batting_style=athlete_in.battingStyle,
        bowling_style=athlete_in.bowlingStyle,
        primary_format=athlete_in.primaryFormat or "T20",
        years_of_experience=athlete_in.yearsOfExperience or 0,
        preferred_position=athlete_in.preferredPosition,
        teams=athlete_in.teams or [],
        tournaments=athlete_in.tournaments or [],
        followers=athlete_in.followers or 0,
        matches=athlete_in.stats.matches if athlete_in.stats else 0,
        runs=athlete_in.stats.runs if athlete_in.stats else 0,
        batting_avg=athlete_in.stats.battingAvg if athlete_in.stats else 0.0,
        strike_rate=athlete_in.stats.strikeRate if athlete_in.stats else 0.0,
        highest_score=athlete_in.stats.highestScore if athlete_in.stats else None,
        wickets=athlete_in.stats.wickets if athlete_in.stats else 0,
        bowling_avg=athlete_in.stats.bowlingAvg if athlete_in.stats else 0.0,
        economy=athlete_in.stats.economy if athlete_in.stats else 0.0,
        best_bowling=athlete_in.stats.bestBowling if athlete_in.stats else None,
        catches=athlete_in.stats.catches if athlete_in.stats else 0,
        stumpings=athlete_in.stats.stumpings if athlete_in.stats else 0,
        stats_source=athlete_in.stats.statsSource if athlete_in.stats else "Self-reported",
        stats_verified=athlete_in.stats.statsVerified if athlete_in.stats else False,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)

    if athlete_in.career:
        for c in athlete_in.career:
            entry = CareerEntry(
                athlete_id=profile.id,
                team=c.team,
                kind=c.kind,
                role_in_team=c.role_in_team,
                from_year=c.from_year,
                to_year=str(c.to_year),
                note=c.note,
            )
            db.add(entry)

    if athlete_in.achievements:
        for ach in athlete_in.achievements:
            ach_entry = Achievement(
                athlete_id=profile.id,
                title=ach.title,
                description=ach.description,
                category=ach.category or "Tournament participation",
                year=ach.year,
                issuer=ach.issuer,
                verified=ach.verified,
                certificate_url=ach.certificate_url,
            )
            db.add(ach_entry)

    db.commit()
    db.refresh(profile)
    return _format_athlete_response(profile, current_user=current_user)


@router.put("/{slug}", response_model=AthleteResponse)
@router.patch("/{slug}", response_model=AthleteResponse)
def update_athlete(
    slug: str,
    athlete_in: AthleteUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Update an existing athlete profile by slug."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.slug == slug).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete not found")

    check_athlete_ownership(athlete, current_user)
    return _apply_athlete_updates(athlete, athlete_in, db, current_user)


def _apply_athlete_updates(athlete: AthleteProfile, athlete_in: AthleteUpdate, db: Session, current_user: Optional[User]) -> Any:
    """Helper applying updates to athlete record."""
    update_data = athlete_in.model_dump(exclude_unset=True)

    # Handle stats object
    if "stats" in update_data and update_data["stats"]:
        stats = update_data.pop("stats")
        if "matches" in stats and stats["matches"] is not None: athlete.matches = stats["matches"]
        if "runs" in stats and stats["runs"] is not None: athlete.runs = stats["runs"]
        if "batting_avg" in stats or "battingAvg" in stats: athlete.batting_avg = stats.get("batting_avg", stats.get("battingAvg"))
        if "strike_rate" in stats or "strikeRate" in stats: athlete.strike_rate = stats.get("strike_rate", stats.get("strikeRate"))
        if "highest_score" in stats or "highestScore" in stats: athlete.highest_score = str(stats.get("highest_score", stats.get("highestScore", "")))
        if "wickets" in stats and stats["wickets"] is not None: athlete.wickets = stats["wickets"]
        if "bowling_avg" in stats or "bowlingAvg" in stats: athlete.bowling_avg = stats.get("bowling_avg", stats.get("bowlingAvg"))
        if "economy" in stats and stats["economy"] is not None: athlete.economy = stats["economy"]
        if "best_bowling" in stats or "bestBowling" in stats: athlete.best_bowling = str(stats.get("best_bowling", stats.get("bestBowling", "")))
        if "catches" in stats and stats["catches"] is not None: athlete.catches = stats["catches"]
        if "stumpings" in stats and stats["stumpings"] is not None: athlete.stumpings = stats["stumpings"]
        if "stats_source" in stats or "statsSource" in stats: athlete.stats_source = stats.get("stats_source", stats.get("statsSource"))
        if "stats_verified" in stats or "statsVerified" in stats: athlete.stats_verified = stats.get("stats_verified", stats.get("statsVerified"))

    # Map camelCase to snake_case column names
    field_map = {
        "avatarUrl": "avatar_url",
        "dateOfBirth": "date_of_birth",
        "ageCategory": "age_category",
        "showAge": "show_age",
        "showDob": "show_dob",
        "primarySport": "primary_sport",
        "currentTeam": "current_team",
        "battingStyle": "batting_style",
        "bowlingStyle": "bowling_style",
        "primaryFormat": "primary_format",
        "yearsOfExperience": "years_of_experience",
        "preferredPosition": "preferred_position",
        "openToOpportunities": "open_to_opportunities",
    }
    for field, value in update_data.items():
        col_name = field_map.get(field, field)
        if hasattr(athlete, col_name):
            setattr(athlete, col_name, value)

    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete, current_user=current_user)
