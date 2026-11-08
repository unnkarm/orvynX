from datetime import datetime
from typing import List, Optional
from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class OpportunityBase(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    type: str  # Trial, Academy admission, Club recruitment, Tournament, Scholarship, Sponsorship
    title: str
    organization: str
    location: str
    deadline: str  # YYYY-MM-DD
    ageCategories: List[str] = Field(default_factory=list, validation_alias=AliasChoices("ageCategories", "age_categories"))
    summary: str
    reviewed: bool = True


class OpportunityCreate(OpportunityBase):
    id: Optional[str] = None


class OpportunityUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    type: Optional[str] = None
    title: Optional[str] = None
    organization: Optional[str] = None
    location: Optional[str] = None
    deadline: Optional[str] = None
    ageCategories: Optional[List[str]] = Field(None, validation_alias=AliasChoices("ageCategories", "age_categories"))
    summary: Optional[str] = None
    reviewed: Optional[bool] = None


class OpportunityResponse(OpportunityBase):
    id: str
    created_by_user_id: Optional[int] = None
    organization_id: Optional[int] = None
    created_at: Optional[datetime] = None


class ApplicationCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    slug: Optional[str] = Field(None, validation_alias=AliasChoices("slug", "athlete_slug"))
    listingId: Optional[str] = Field(None, validation_alias=AliasChoices("listingId", "opportunity_id"))


class ApplicationStatusUpdate(BaseModel):
    status: str  # New, Shortlisted, Declined


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    id: int
    slug: str = Field(..., validation_alias=AliasChoices("slug", "athlete_slug"))
    listingId: str = Field(..., validation_alias=AliasChoices("listingId", "opportunity_id"))
    opportunity_title: Optional[str] = None
    status: str
    applied_at: Optional[datetime] = None
