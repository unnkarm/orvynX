import uuid
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user_optional, get_db
from app.models.opportunity import Application, Opportunity
from app.models.user import User
from app.schemas.opportunity import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatusUpdate,
    OpportunityCreate,
    OpportunityResponse,
)

router = APIRouter()


def _format_opportunity(o: Opportunity) -> dict:
    return {
        "id": o.id,
        "type": o.type,
        "title": o.title,
        "organization": o.organization,
        "location": o.location,
        "deadline": o.deadline,
        "ageCategories": o.age_categories or [],
        "summary": o.summary,
        "reviewed": o.reviewed,
        "created_at": o.created_at,
    }


@router.get("/", response_model=List[OpportunityResponse])
def list_opportunities(
    type: Optional[str] = Query(None, description="Opportunity type (e.g. Trial, Academy admission)"),
    only_reviewed: bool = Query(True, description="Only return reviewed listings"),
    db: Session = Depends(get_db),
) -> Any:
    """
    List open opportunities sorted by closing deadline.
    """
    query = db.query(Opportunity)
    if only_reviewed:
        query = query.filter(Opportunity.reviewed == True)
    if type and type != "All":
        query = query.filter(Opportunity.type == type)

    opportunities = query.order_by(Opportunity.deadline.asc()).all()
    return [_format_opportunity(o) for o in opportunities]


@router.post("/", response_model=OpportunityResponse, status_code=status.HTTP_201_CREATED)
def create_opportunity(
    opp_in: OpportunityCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> Any:
    """
    Publish a new opportunity listing. Sponsorships default to unreviewed until vetted.
    """
    opp_id = opp_in.id or f"op-{uuid.uuid4().hex[:6]}"
    is_sponsorship = opp_in.type.lower() == "sponsorship"
    reviewed = False if is_sponsorship else opp_in.reviewed

    opp = Opportunity(
        id=opp_id,
        type=opp_in.type,
        title=opp_in.title,
        organization=opp_in.organization,
        location=opp_in.location,
        deadline=opp_in.deadline,
        age_categories=opp_in.ageCategories,
        summary=opp_in.summary,
        reviewed=reviewed,
        created_by_user_id=current_user.id if current_user else None,
    )
    db.add(opp)
    db.commit()
    db.refresh(opp)
    return _format_opportunity(opp)


@router.get("/{id}", response_model=OpportunityResponse)
def get_opportunity(id: str, db: Session = Depends(get_db)) -> Any:
    """Get single opportunity by ID."""
    opp = db.query(Opportunity).filter(Opportunity.id == id).first()
    if not opp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found")
    return _format_opportunity(opp)


@router.post("/{id}/apply", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def apply_to_opportunity(
    id: str,
    athlete_slug: str = Query(..., description="Athlete slug applying for this opportunity"),
    db: Session = Depends(get_db),
) -> Any:
    """Apply to an opportunity listing."""
    opp = db.query(Opportunity).filter(Opportunity.id == id).first()
    if not opp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found")

    # Check for existing application
    existing = db.query(Application).filter(
        Application.opportunity_id == id,
        Application.athlete_slug == athlete_slug,
    ).first()
    if existing:
        return {
            "id": existing.id,
            "slug": existing.athlete_slug,
            "listingId": existing.opportunity_id,
            "status": existing.status,
            "applied_at": existing.applied_at,
        }

    app = Application(
        opportunity_id=id,
        athlete_slug=athlete_slug,
        status="New",
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    return {
        "id": app.id,
        "slug": app.athlete_slug,
        "listingId": app.opportunity_id,
        "status": app.status,
        "applied_at": app.applied_at,
    }


@router.get("/applications/all", response_model=List[ApplicationResponse])
def get_all_applications(db: Session = Depends(get_db)) -> Any:
    """List all candidate applications across listings (for organization dashboard)."""
    apps = db.query(Application).all()
    return [
        {
            "id": a.id,
            "slug": a.athlete_slug,
            "listingId": a.opportunity_id,
            "status": a.status,
            "applied_at": a.applied_at,
        }
        for a in apps
    ]


@router.patch("/{id}/applicants/{athlete_slug}", response_model=ApplicationResponse)
def update_applicant_status(
    id: str,
    athlete_slug: str,
    status_update: ApplicationStatusUpdate,
    db: Session = Depends(get_db),
) -> Any:
    """Update applicant status (e.g. Shortlisted or Declined)."""
    app = db.query(Application).filter(
        Application.opportunity_id == id,
        Application.athlete_slug == athlete_slug,
    ).first()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    app.status = status_update.status
    db.commit()
    db.refresh(app)
    return {
        "id": app.id,
        "slug": app.athlete_slug,
        "listingId": app.opportunity_id,
        "status": app.status,
        "applied_at": app.applied_at,
    }
