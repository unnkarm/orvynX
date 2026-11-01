from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

try:
    import email_validator  # noqa: F401
    from pydantic import EmailStr
except ImportError:
    # Graceful fallback to str if email-validator is not yet installed
    EmailStr = str  # type: ignore


class UserBase(BaseModel):
    email: EmailStr
    name: str = Field(..., min_length=1)
    role: str = Field(default="athlete")  # athlete, scout, organization


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
