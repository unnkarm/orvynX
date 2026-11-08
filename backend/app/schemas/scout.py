from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class ScoutProfileBase(BaseModel):
    designation: str = Field(default="Talent Scout")
    organization: Optional[str] = None
    sports_covered: List[str] = Field(default_factory=lambda: ["Cricket"])
    location: str = Field(default="India")
    experience_years: int = Field(default=0)
    accreditations: Optional[str] = None
    bio: Optional[str] = ""


class ScoutProfileCreate(ScoutProfileBase):
    pass


class ScoutProfileUpdate(BaseModel):
    designation: Optional[str] = None
    organization: Optional[str] = None
    sports_covered: Optional[List[str]] = None
    location: Optional[str] = None
    experience_years: Optional[int] = None
    accreditations: Optional[str] = None
    bio: Optional[str] = None


class ScoutProfileResponse(ScoutProfileBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    name: Optional[str] = None
    email: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ScoutShortlistCreate(BaseModel):
    athlete_slug: str
    notes: Optional[str] = ""


class ScoutShortlistResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    scout_user_id: int
    athlete_slug: str
    notes: Optional[str] = ""
    created_at: Optional[datetime] = None
    athlete: Optional[dict] = None


class ContactRequestCreate(BaseModel):
    athlete_slug: str
    subject: str = Field(..., min_length=3)
    message: str = Field(..., min_length=5)


class ContactRequestUpdate(BaseModel):
    status: str = Field(..., pattern="^(Pending|Accepted|Declined)$")


class ContactRequestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sender_user_id: int
    sender_name: Optional[str] = None
    sender_organization: Optional[str] = None
    athlete_slug: str
    subject: str
    message: str
    status: str
    created_at: Optional[datetime] = None
