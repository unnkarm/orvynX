from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_user_organization, require_organization
from app.models.opportunity import Application, Opportunity
from app.models.organization import OrganizationMember, OrganizationProfile
from app.models.user import User
from app.schemas.opportunity import ApplicationResponse
from app.schemas.organization import (
    OrganizationProfileResponse,
    OrganizationProfileUpdate,
    StaffMemberCreate,
    StaffMemberResponse,
)

router = APIRouter()


@router.get("/me", response_model=OrganizationProfileResponse)
def get_my_organization(
    current_user: User = Depends(require_organization),
    db: Session = Depends(get_db),
) -> Any:
    """Get the organization profile associated with the current user."""
    org = get_user_organization(current_user, db)
    if not org:
        # Create initial profile
        org = OrganizationProfile(
            user_id=current_user.id,
            name=current_user.name,
            org_type="Academy",
            sports_supported=["Cricket"],
            location="India",
            contact_person=current_user.name,
            contact_email=current_user.email,
            verification_status="Pending Verification",
            about="",
        )
        db.add(org)
        db.commit()
        db.refresh(org)
        # Add creator as admin
        db.add(OrganizationMember(organization_id=org.id, user_id=current_user.id, role_in_org="admin"))
        db.commit()

    staff_count = db.query(OrganizationMember).filter(OrganizationMember.organization_id == org.id).count()
    opps_count = db.query(Opportunity).filter(
        (Opportunity.organization_id == org.id) | (Opportunity.created_by_user_id == current_user.id)
    ).count()

    return {
        "id": org.id,
        "user_id": org.user_id,
        "name": org.name,
        "org_type": org.org_type,
        "sports_supported": org.sports_supported or ["Cricket"],
        "location": org.location,
        "contact_person": org.contact_person,
        "contact_email": org.contact_email,
        "contact_phone": org.contact_phone,
        "website": org.website,
        "verification_status": org.verification_status,
        "about": org.about,
        "created_at": org.created_at,
        "updated_at": org.updated_at,
        "staff_count": staff_count,
        "opportunities_count": opps_count,
    }


@router.put("/me", response_model=OrganizationProfileResponse)
def update_my_organization(
    org_in: OrganizationProfileUpdate,
    current_user: User = Depends(require_organization),
    db: Session = Depends(get_db),
) -> Any:
    """Update organization profile information (e.g. during onboarding or settings)."""
    org = get_user_organization(current_user, db)
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")

    # Enforce admin permission for modifying org profile
    if org.user_id != current_user.id:
        membership = db.query(OrganizationMember).filter(
            OrganizationMember.organization_id == org.id,
            OrganizationMember.user_id == current_user.id,
        ).first()
        if not membership or membership.role_in_org != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only organization administrators can update organization details.",
            )

    data = org_in.model_dump(exclude_unset=True)
    # Organization verification status cannot be self-elevated by user unless admin
    if "verification_status" in data and current_user.role != "admin":
        data.pop("verification_status")

    for field, val in data.items():
        if hasattr(org, field):
            setattr(org, field, val)

    db.commit()
    db.refresh(org)

    staff_count = db.query(OrganizationMember).filter(OrganizationMember.organization_id == org.id).count()
    opps_count = db.query(Opportunity).filter(
        (Opportunity.organization_id == org.id) | (Opportunity.created_by_user_id == current_user.id)
    ).count()

    return {
        "id": org.id,
        "user_id": org.user_id,
        "name": org.name,
        "org_type": org.org_type,
        "sports_supported": org.sports_supported or ["Cricket"],
        "location": org.location,
        "contact_person": org.contact_person,
        "contact_email": org.contact_email,
        "contact_phone": org.contact_phone,
        "website": org.website,
        "verification_status": org.verification_status,
        "about": org.about,
        "created_at": org.created_at,
        "updated_at": org.updated_at,
        "staff_count": staff_count,
        "opportunities_count": opps_count,
    }


@router.get("/staff", response_model=List[StaffMemberResponse])
def list_staff_members(
    current_user: User = Depends(require_organization),
    db: Session = Depends(get_db),
) -> Any:
    """List staff members of current organization."""
    org = get_user_organization(current_user, db)
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")

    members = db.query(OrganizationMember).filter(OrganizationMember.organization_id == org.id).all()
    results = []
    for m in members:
        u = m.user
        results.append({
            "id": m.id,
            "organization_id": m.organization_id,
            "user_id": m.user_id,
            "name": u.name if u else "Staff Member",
            "email": u.email if u else "",
            "role_in_org": m.role_in_org,
            "created_at": m.created_at,
        })
    return results


@router.post("/staff", response_model=StaffMemberResponse, status_code=status.HTTP_201_CREATED)
def add_staff_member(
    staff_in: StaffMemberCreate,
    current_user: User = Depends(require_organization),
    db: Session = Depends(get_db),
) -> Any:
    """
    Add a user as a staff member of the organization.
    Only organization administrators can manage staff members.
    """
    org = get_user_organization(current_user, db)
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")

    # Enforce that caller is org admin
    if org.user_id != current_user.id:
        membership = db.query(OrganizationMember).filter(
            OrganizationMember.organization_id == org.id,
            OrganizationMember.user_id == current_user.id,
        ).first()
        if not membership or membership.role_in_org != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only organization administrators can add staff members.",
            )

    target_user = db.query(User).filter(User.email == staff_in.email.strip()).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with email '{staff_in.email}' not found. They must register an account first.",
        )

    # Do not allow organization to add an athlete as staff if athlete separation is enforced
    if target_user.role == "athlete":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot add an athlete account as organization staff. Staff accounts must be coach, scout, or organization accounts.",
        )

    existing_member = db.query(OrganizationMember).filter(
        OrganizationMember.organization_id == org.id,
        OrganizationMember.user_id == target_user.id,
    ).first()
    if existing_member:
        existing_member.role_in_org = staff_in.role_in_org
        db.commit()
        db.refresh(existing_member)
        return {
            "id": existing_member.id,
            "organization_id": existing_member.organization_id,
            "user_id": existing_member.user_id,
            "name": target_user.name,
            "email": target_user.email,
            "role_in_org": existing_member.role_in_org,
            "created_at": existing_member.created_at,
        }

    member = OrganizationMember(
        organization_id=org.id,
        user_id=target_user.id,
        role_in_org=staff_in.role_in_org,
    )
    db.add(member)
    db.commit()
    db.refresh(member)

    return {
        "id": member.id,
        "organization_id": member.organization_id,
        "user_id": member.user_id,
        "name": target_user.name,
        "email": target_user.email,
        "role_in_org": member.role_in_org,
        "created_at": member.created_at,
    }


@router.delete("/staff/{member_id}", status_code=status.HTTP_200_OK)
def remove_staff_member(
    member_id: int,
    current_user: User = Depends(require_organization),
    db: Session = Depends(get_db),
) -> Any:
    """Remove a staff member from the organization. Only organization admin can remove staff."""
    org = get_user_organization(current_user, db)
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")

    if org.user_id != current_user.id:
        membership = db.query(OrganizationMember).filter(
            OrganizationMember.organization_id == org.id,
            OrganizationMember.user_id == current_user.id,
        ).first()
        if not membership or membership.role_in_org != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only organization administrators can remove staff members.",
            )

    target_member = db.query(OrganizationMember).filter(OrganizationMember.id == member_id).first()
    if not target_member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Staff member not found")
    if target_member.organization_id != org.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to manage staff for another organization.",
        )

    # Prevent owner from removing themselves
    if target_member.user_id == org.user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot remove the organization account owner.")

    db.delete(target_member)
    db.commit()
    return {"message": "Staff member removed successfully"}


@router.get("/applications", response_model=List[ApplicationResponse])
def get_organization_applications(
    current_user: User = Depends(require_organization),
    db: Session = Depends(get_db),
) -> Any:
    """
    List all candidate applications received strictly for opportunities created by or belonging to this organization.
    """
    org = get_user_organization(current_user, db)
    org_id = org.id if org else None

    # Find all opportunity IDs owned by this org or user
    opp_query = db.query(Opportunity).filter(
        (Opportunity.created_by_user_id == current_user.id) |
        (Opportunity.organization_id == org_id if org_id else False)
    )
    my_opps = {o.id: o.title for o in opp_query.all()}

    if not my_opps:
        return []

    apps = db.query(Application).filter(Application.opportunity_id.in_(list(my_opps.keys()))).order_by(Application.applied_at.desc()).all()
    return [
        {
            "id": a.id,
            "slug": a.athlete_slug,
            "listingId": a.opportunity_id,
            "opportunity_title": my_opps.get(a.opportunity_id, "Listing"),
            "status": a.status,
            "applied_at": a.applied_at,
        }
        for a in apps
    ]
