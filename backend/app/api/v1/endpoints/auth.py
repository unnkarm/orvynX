from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.config import settings
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.athlete import AthleteProfile
from app.models.organization import OrganizationMember, OrganizationProfile
from app.models.scout import ScoutProfile
from app.models.user import User
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserLogin, UserResponse

router = APIRouter()


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)) -> Any:
    """
    Register a new user account (athlete, scout, or organization) and return a JWT access token.
    """
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists.",
        )
    
    role = user_in.role.lower().strip()
    if role not in ["athlete", "scout", "coach", "organization", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role '{role}'. Allowed roles: athlete, scout, coach, organization.",
        )

    user = User(
        email=user_in.email,
        name=user_in.name,
        role=role,
        hashed_password=get_password_hash(user_in.password),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # 1. If registered as athlete, create initial athlete profile stub
    if user.role == "athlete":
        slug = user.name.lower().strip().replace(" ", "-")
        base_slug = slug
        count = 1
        while db.query(AthleteProfile).filter(AthleteProfile.slug == slug).first():
            slug = f"{base_slug}-{count}"
            count += 1

        profile = AthleteProfile(
            user_id=user.id,
            slug=slug,
            name=user.name,
            age=18,
            age_category="Under 19",
            location="India",
            role="Batter",
            batting_style="Right-hand bat",
            bowling_style="Does not bowl",
            level="Club",
            teams=[],
            tournaments=[],
            bio=f"Profile for {user.name}",
        )
        db.add(profile)
        db.commit()

    # 2. If registered as scout or coach, create initial scout profile stub
    elif user.role in ["scout", "coach"]:
        scout_prof = ScoutProfile(
            user_id=user.id,
            designation="Talent Scout" if user.role == "scout" else "Coach",
            organization="",
            sports_covered=["Cricket"],
            location="India",
            experience_years=0,
            bio=f"Scout profile for {user.name}",
        )
        db.add(scout_prof)
        db.commit()

    # 3. If registered as organization, create initial organization profile stub
    elif user.role == "organization":
        org_prof = OrganizationProfile(
            user_id=user.id,
            name=user.name,
            org_type="Academy",
            sports_supported=["Cricket"],
            location="India",
            contact_person=user.name,
            contact_email=user.email,
            verification_status="Pending Verification",
            about=f"Organization profile for {user.name}",
        )
        db.add(org_prof)
        db.commit()
        db.refresh(org_prof)

        # Register creator as admin member
        admin_member = OrganizationMember(
            organization_id=org_prof.id,
            user_id=user.id,
            role_in_org="admin",
        )
        db.add(admin_member)
        db.commit()

    token = create_access_token(
        subject=user.id,
        role=user.role,
        name=user.name,
    )
    athlete_slug = user.athlete_profile.slug if user.athlete_profile else None
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role,
        "name": user.name,
        "slug": athlete_slug,
        "user_id": user.id,
    }


@router.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)) -> Any:
    """
    JSON-based login endpoint. Validates email and password, returning JWT access token.
    """
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user.")

    token = create_access_token(
        subject=user.id,
        role=user.role,
        name=user.name,
    )
    athlete_slug = user.athlete_profile.slug if user.athlete_profile else None
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role,
        "name": user.name,
        "slug": athlete_slug,
        "user_id": user.id,
    }


@router.post("/token", response_model=Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Any:
    """
    OAuth2 compatible token login for Swagger UI and OAuth2 clients.
    """
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = create_access_token(
        subject=user.id,
        role=user.role,
        name=user.name,
    )
    athlete_slug = user.athlete_profile.slug if user.athlete_profile else None
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role,
        "name": user.name,
        "slug": athlete_slug,
        "user_id": user.id,
    }


@router.get("/me", response_model=UserResponse)
def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get the current authenticated user's account info with verified database role and profile status."""
    slug = current_user.athlete_profile.slug if current_user.athlete_profile else None
    scout_id = current_user.scout_profile.id if current_user.scout_profile else None
    org_id = current_user.organization_profile.id if current_user.organization_profile else None

    onboarding_completed = False
    if current_user.role == "athlete" and current_user.athlete_profile:
        onboarding_completed = bool(current_user.athlete_profile.location and current_user.athlete_profile.role)
    elif current_user.role in ["scout", "coach"] and current_user.scout_profile:
        onboarding_completed = bool(current_user.scout_profile.designation and current_user.scout_profile.organization)
    elif current_user.role == "organization" and current_user.organization_profile:
        onboarding_completed = bool(current_user.organization_profile.name and current_user.organization_profile.org_type)

    return {
        "id": current_user.id,
        "email": current_user.email,
        "name": current_user.name,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at,
        "slug": slug,
        "scout_id": scout_id,
        "organization_id": org_id,
        "onboarding_completed": onboarding_completed,
    }
