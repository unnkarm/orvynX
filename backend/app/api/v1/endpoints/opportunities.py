import uuid
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import (
    check_organization_ownership,
    get_current_user,
    get_current_user_optional,
    get_db,
    get_user_organization,
    require_athlete,
    require_organization,
)
from app.models.athlete import AthleteProfile
from app.models.opportunity import Application, Opportunity
from app.models.user import User
from app.schemas.opportunity import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatusUpdate,
    OpportunityCreate,
    OpportunityResponse,
    OpportunityUpdate,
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
        "created_by_user_id": o.created_by_user_id,
        "organization_id": o.organization_id,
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
    current_user: User = Depends(require_organization),
) -> Any:
    """
    Publish a new opportunity listing. Only authenticated organizations can publish listings.
    Sponsorships default to unreviewed until vetted.
    """
    require_organization(current_user)
    opp_id = opp_in.id or f"op-{uuid.uuid4().hex[:6]}"
    is_sponsorship = opp_in.type.lower() == "sponsorship"
    reviewed = False if is_sponsorship else opp_in.reviewed

    # Associate with user's organization profile if exists
    org_profile = get_user_organization(current_user, db)
    org_name = opp_in.organization or (org_profile.name if org_profile else current_user.name)

    opp = Opportunity(
        id=opp_id,
        type=opp_in.type,
        title=opp_in.title,
        organization=org_name,
        location=opp_in.location,
        deadline=opp_in.deadline,
        age_categories=opp_in.ageCategories,
        summary=opp_in.summary,
        reviewed=reviewed,
        created_by_user_id=current_user.id,
        organization_id=org_profile.id if org_profile else None,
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


@router.put("/{id}", response_model=OpportunityResponse)
def update_opportunity(
    id: str,
    opp_in: OpportunityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_organization),
) -> Any:
    """Update an opportunity listing. Enforces organization ownership."""
    opp = db.query(Opportunity).filter(Opportunity.id == id).first()
    if not opp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found")

    check_organization_ownership(opp, current_user, db)

    data = opp_in.model_dump(exclude_unset=True)
    if "ageCategories" in data:
        opp.age_categories = data.pop("ageCategories")
    for field, val in data.items():
        if hasattr(opp, field):
            setattr(opp, field, val)

    db.commit()
    db.refresh(opp)
    return _format_opportunity(opp)


@router.delete("/{id}", status_code=status.HTTP_200_OK)
def delete_opportunity(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_organization),
) -> Any:
    """Delete an opportunity listing. Enforces organization ownership."""
    opp = db.query(Opportunity).filter(Opportunity.id == id).first()
    if not opp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found")

    check_organization_ownership(opp, current_user, db)

    db.delete(opp)
    db.commit()
    return {"message": "Opportunity deleted successfully"}


@router.post("/{id}/apply", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def apply_to_opportunity(
    id: str,
    athlete_slug: Optional[str] = Query(None, description="Athlete slug applying for this opportunity"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_athlete),
) -> Any:
    """
    Apply to an opportunity listing.
    Only authenticated athletes can apply, and they can only apply for themselves.
    """
    require_athlete(current_user)
    opp = db.query(Opportunity).filter(Opportunity.id == id).first()
    if not opp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found")

    # Get athlete's own profile
    profile = current_user.athlete_profile
    if not profile:
        profile = db.query(AthleteProfile).filter(AthleteProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must complete your athlete profile before applying for opportunities.",
        )

    # If athlete_slug parameter was passed as string, verify it matches the user's own profile
    if isinstance(athlete_slug, str) and athlete_slug != profile.slug and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot apply on behalf of another athlete.",
        )

    slug_to_use = profile.slug

    # Check for existing application
    existing = db.query(Application).filter(
        Application.opportunity_id == id,
        Application.athlete_slug == slug_to_use,
    ).first()
    if existing:
        return {
            "id": existing.id,
            "slug": existing.athlete_slug,
            "listingId": existing.opportunity_id,
            "opportunity_title": opp.title,
            "status": existing.status,
            "applied_at": existing.applied_at,
        }

    app = Application(
        opportunity_id=id,
        athlete_slug=slug_to_use,
        athlete_user_id=current_user.id,
        status="New",
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    return {
        "id": app.id,
        "slug": app.athlete_slug,
        "listingId": app.opportunity_id,
        "opportunity_title": opp.title,
        "status": app.status,
        "applied_at": app.applied_at,
    }


@router.get("/applications/me", response_model=List[ApplicationResponse])
def get_my_applications(
    current_user: User = Depends(require_athlete),
    db: Session = Depends(get_db),
) -> Any:
    """List applications submitted by the current authenticated athlete."""
    slug = current_user.athlete_profile.slug if current_user.athlete_profile else None
    query = db.query(Application).filter(
        (Application.athlete_user_id == current_user.id) |
        (Application.athlete_slug == slug if slug else False)
    ).order_by(Application.applied_at.desc())

    apps = query.all()
    results = []
    for a in apps:
        opp = db.query(Opportunity).filter(Opportunity.id == a.opportunity_id).first()
        results.append({
            "id": a.id,
            "slug": a.athlete_slug,
            "listingId": a.opportunity_id,
            "opportunity_title": opp.title if opp else "Opportunity",
            "status": a.status,
            "applied_at": a.applied_at,
        })
    return results


@router.get("/applications/all", response_model=List[ApplicationResponse])
def get_all_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """
    List candidate applications.
    Organizations only see applications to their own listings.
    Admins see all applications.
    Other roles are denied.
    """
    if current_user.role not in ["organization", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organizations and administrators can view candidate applications.",
        )

    if current_user.role == "admin":
        apps = db.query(Application).all()
    else:
        org = get_user_organization(current_user, db)
        org_id = org.id if org else None
        my_opp_ids = [
            o.id for o in db.query(Opportunity).filter(
                (Opportunity.created_by_user_id == current_user.id) |
                (Opportunity.organization_id == org_id if org_id else False)
            ).all()
        ]
        apps = db.query(Application).filter(Application.opportunity_id.in_(my_opp_ids)).all()

    results = []
    for a in apps:
        opp = db.query(Opportunity).filter(Opportunity.id == a.opportunity_id).first()
        results.append({
            "id": a.id,
            "slug": a.athlete_slug,
            "listingId": a.opportunity_id,
            "opportunity_title": opp.title if opp else "Opportunity",
            "status": a.status,
            "applied_at": a.applied_at,
        })
    return results


@router.patch("/{id}/applicants/{athlete_slug}", response_model=ApplicationResponse)
def update_applicant_status(
    id: str,
    athlete_slug: str,
    status_update: ApplicationStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_organization),
) -> Any:
    """
    Update applicant status (e.g. Shortlisted or Declined).
    Enforces that only the organization owning the opportunity can update applicant status.
    """
    opp = db.query(Opportunity).filter(Opportunity.id == id).first()
    if not opp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found")

    check_organization_ownership(opp, current_user, db)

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
        "opportunity_title": opp.title,
        "status": app.status,
        "applied_at": app.applied_at,
    }
