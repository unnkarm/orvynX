from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user_optional, get_db
from app.models.athlete import Achievement, AthleteProfile, CareerEntry
from app.models.user import User
from app.schemas.athlete import (
    AchievementSchema,
    AthleteCreate,
    AthleteResponse,
    AthleteUpdate,
    CareerEntrySchema,
)

router = APIRouter()


def _format_athlete_response(a: AthleteProfile) -> dict:
    """Helper to convert AthleteProfile model into dict matching AthleteResponse."""
    return {
        "id": a.id,
        "slug": a.slug,
        "name": a.name,
        "age": a.age,
        "ageCategory": a.age_category,
        "location": a.location,
        "role": a.role,
        "battingStyle": a.batting_style,
        "bowlingStyle": a.bowling_style,
        "level": a.level,
        "teams": a.teams or [],
        "tournaments": a.tournaments or [],
        "stats": {
            "matches": a.matches or 0,
            "runs": a.runs or 0,
            "battingAvg": a.batting_avg or 0.0,
            "strikeRate": a.strike_rate or 0.0,
            "wickets": a.wickets or 0,
            "economy": a.economy or 0.0,
        },
        "bio": a.bio or "",
        "career": [
            {
                "team": c.team,
                "kind": c.kind,
                "from": c.from_year,
                "to": c.to_year,
                "note": c.note,
            }
            for c in a.career
        ],
        "achievements": [
            {
                "title": ach.title,
                "year": ach.year,
                "issuer": ach.issuer,
                "verified": ach.verified,
                "certificate_url": ach.certificate_url,
            }
            for ach in a.achievements
        ],
        "followers": a.followers or 0,
        "avatar_url": a.avatar_url,
    }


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
    db: Session = Depends(get_db),
) -> Any:
    """
    Search, filter, and sort athlete profiles. Matches the Discover page capabilities.
    """
    query = db.query(AthleteProfile)

    if q and q.strip():
        term = f"%{q.strip().lower()}%"
        query = query.filter(
            or_(
                AthleteProfile.name.ilike(term),
                AthleteProfile.location.ilike(term),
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

    # Sort ordering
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

    # In-memory post-filters for JSON tournaments and verified achievement counts
    if tournament:
        athletes = [a for a in athletes if a.tournaments and tournament in a.tournaments]
    if verifiedOnly:
        athletes = [a for a in athletes if any(ach.verified for ach in a.achievements)]

    return [_format_athlete_response(a) for a in athletes]


@router.get("/{slug}", response_model=AthleteResponse)
def get_athlete(slug: str, db: Session = Depends(get_db)) -> Any:
    """Get an athlete profile by their unique slug."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.slug == slug).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete not found")
    return _format_athlete_response(athlete)


@router.post("/", response_model=AthleteResponse, status_code=status.HTTP_201_CREATED)
def create_athlete(
    athlete_in: AthleteCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> Any:
    """Create an athlete profile."""
    existing = db.query(AthleteProfile).filter(AthleteProfile.slug == athlete_in.slug).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"An athlete with slug '{athlete_in.slug}' already exists.",
        )

    profile = AthleteProfile(
        user_id=current_user.id if current_user else None,
        slug=athlete_in.slug,
        name=athlete_in.name,
        age=athlete_in.age,
        age_category=athlete_in.ageCategory,
        location=athlete_in.location,
        role=athlete_in.role,
        batting_style=athlete_in.battingStyle,
        bowling_style=athlete_in.bowlingStyle,
        level=athlete_in.level,
        teams=athlete_in.teams or [],
        tournaments=athlete_in.tournaments or [],
        bio=athlete_in.bio or "",
        followers=athlete_in.followers or 0,
        matches=athlete_in.stats.matches if athlete_in.stats else 0,
        runs=athlete_in.stats.runs if athlete_in.stats else 0,
        batting_avg=athlete_in.stats.battingAvg if athlete_in.stats else 0.0,
        strike_rate=athlete_in.stats.strikeRate if athlete_in.stats else 0.0,
        wickets=athlete_in.stats.wickets if athlete_in.stats else 0,
        economy=athlete_in.stats.economy if athlete_in.stats else 0.0,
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
                year=ach.year,
                issuer=ach.issuer,
                verified=ach.verified,
                certificate_url=ach.certificate_url,
            )
            db.add(ach_entry)

    db.commit()
    db.refresh(profile)
    return _format_athlete_response(profile)


@router.put("/{slug}", response_model=AthleteResponse)
@router.patch("/{slug}", response_model=AthleteResponse)
def update_athlete(
    slug: str,
    athlete_in: AthleteUpdate,
    db: Session = Depends(get_db),
) -> Any:
    """Update an existing athlete profile."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.slug == slug).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete not found")

    update_data = athlete_in.model_dump(exclude_unset=True)
    if "stats" in update_data and update_data["stats"]:
        stats = update_data.pop("stats")
        if "matches" in stats and stats["matches"] is not None: athlete.matches = stats["matches"]
        if "runs" in stats and stats["runs"] is not None: athlete.runs = stats["runs"]
        if "batting_avg" in stats or "battingAvg" in stats: athlete.batting_avg = stats.get("batting_avg", stats.get("battingAvg"))
        if "strike_rate" in stats or "strikeRate" in stats: athlete.strike_rate = stats.get("strike_rate", stats.get("strikeRate"))
        if "wickets" in stats and stats["wickets"] is not None: athlete.wickets = stats["wickets"]
        if "economy" in stats and stats["economy"] is not None: athlete.economy = stats["economy"]

    field_map = {
        "battingStyle": "batting_style",
        "bowlingStyle": "bowling_style",
        "ageCategory": "age_category",
    }
    for field, value in update_data.items():
        col_name = field_map.get(field, field)
        if hasattr(athlete, col_name):
            setattr(athlete, col_name, value)

    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete)


@router.post("/{slug}/achievements", response_model=AthleteResponse)
def add_achievement(
    slug: str,
    achievement_in: AchievementSchema,
    db: Session = Depends(get_db),
) -> Any:
    """Add an achievement or certification to an athlete's profile."""
    athlete = db.query(AthleteProfile).filter(AthleteProfile.slug == slug).first()
    if not athlete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete not found")

    ach = Achievement(
        athlete_id=athlete.id,
        title=achievement_in.title,
        year=achievement_in.year,
        issuer=achievement_in.issuer,
        verified=achievement_in.verified,
        certificate_url=achievement_in.certificate_url,
    )
    db.add(ach)
    db.commit()
    db.refresh(athlete)
    return _format_athlete_response(athlete)
