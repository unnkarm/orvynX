from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.config import settings
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.user import User
from app.models.athlete import AthleteProfile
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
    
    user = User(
        email=user_in.email,
        name=user_in.name,
        role=user_in.role.lower(),
        hashed_password=get_password_hash(user_in.password),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # If registered as athlete, create initial athlete profile stub if slug available
    if user.role == "athlete":
        slug = user.name.lower().strip().replace(" ", "-")
        # Ensure unique slug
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
def get_current_user_profile(current_user: User = Depends(get_current_user)) -> Any:
    """Get the current authenticated user's account info."""
    return current_user
