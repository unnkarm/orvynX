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


class OpportunityResponse(OpportunityBase):
    id: str
    created_at: Optional[datetime] = None


class ApplicationCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    slug: str = Field(..., validation_alias=AliasChoices("slug", "athlete_slug"))
    listingId: str = Field(..., validation_alias=AliasChoices("listingId", "opportunity_id"))


class ApplicationStatusUpdate(BaseModel):
    status: str  # New, Shortlisted, Declined


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    id: int
    slug: str = Field(..., validation_alias=AliasChoices("slug", "athlete_slug"))
    listingId: str = Field(..., validation_alias=AliasChoices("listingId", "opportunity_id"))
    status: str
    applied_at: Optional[datetime] = None
