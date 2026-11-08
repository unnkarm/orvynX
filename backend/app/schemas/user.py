from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

try:
    import email_validator  # noqa: F401
    from pydantic import EmailStr
except ImportError:
    EmailStr = str  # type: ignore


class UserBase(BaseModel):
    email: EmailStr
    name: str = Field(..., min_length=1)
    role: str = Field(default="athlete")  # athlete, scout, coach, organization


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: Optional[datetime] = None
    slug: Optional[str] = None
    scout_id: Optional[int] = None
    organization_id: Optional[int] = None
    onboarding_completed: bool = False
