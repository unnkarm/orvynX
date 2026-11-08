from typing import Generator, List, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.athlete import AthleteProfile
from app.models.opportunity import Opportunity
from app.models.organization import OrganizationMember, OrganizationProfile
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login",
    auto_error=False,
)


def get_current_user(
    db: Session = Depends(get_db),
    token: Optional[str] = Depends(oauth2_scheme)
) -> User:
    """Dependency that extracts the authenticated user from the JWT token."""
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    payload = decode_access_token(token)
    if not payload or not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    return user


def get_current_user_optional(
    db: Session = Depends(get_db),
    token: Optional[str] = Depends(oauth2_scheme)
) -> Optional[User]:
    """Dependency that returns the user if token is provided, otherwise None."""
    if not token:
        return None
    try:
        return get_current_user(db=db, token=token)
    except HTTPException:
        return None


def require_role(allowed_roles: List[str]):
    """Dependency factory checking that the current user has one of the allowed roles."""
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        user_role = (current_user.role or "").lower()
        allowed = [r.lower() for r in allowed_roles]
        if user_role not in allowed and "admin" not in allowed and user_role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Operation not permitted for role '{current_user.role}'. Required: {allowed_roles}",
            )
        return current_user
    return role_checker


# Convenient role-specific dependencies
require_athlete = require_role(["athlete", "admin"])
require_scout = require_role(["scout", "coach", "admin"])
require_organization = require_role(["organization", "admin"])


def check_athlete_ownership(athlete: AthleteProfile, current_user: User) -> None:
    """Enforces that an athlete profile can only be modified by its owner or an admin."""
    if athlete.user_id is None:
        if current_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to edit this profile.",
            )
    elif athlete.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to edit another athlete's profile.",
        )


def check_organization_ownership(opportunity: Opportunity, current_user: User, db: Session) -> None:
    """
    Enforces that an opportunity listing can only be modified/managed by:
    1. The creator user.
    2. A staff member of the organization associated with the opportunity.
    3. An administrator.
    """
    if current_user.role == "admin":
        return

    # Direct creator match
    if opportunity.created_by_user_id == current_user.id:
        return

    # Organization profile match
    if opportunity.organization_id is not None:
        org_profile = db.query(OrganizationProfile).filter(OrganizationProfile.id == opportunity.organization_id).first()
        if org_profile and org_profile.user_id == current_user.id:
            return

        # Check membership in organization staff
        membership = db.query(OrganizationMember).filter(
            OrganizationMember.organization_id == opportunity.organization_id,
            OrganizationMember.user_id == current_user.id,
        ).first()
        if membership:
            return

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You are not authorized to manage this opportunity or its applicants.",
    )


def get_user_organization(current_user: User, db: Session) -> Optional[OrganizationProfile]:
    """Helper returning the organization profile owned by or associated with current user."""
    # 1. Primary owner
    org = db.query(OrganizationProfile).filter(OrganizationProfile.user_id == current_user.id).first()
    if org:
        return org

    # 2. Staff member
    member = db.query(OrganizationMember).filter(OrganizationMember.user_id == current_user.id).first()
    if member:
        return member.organization

    return None
