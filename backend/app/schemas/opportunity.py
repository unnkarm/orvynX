from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class OpportunityBase(BaseModel):
    type: str  # Trial, Academy admission, Club recruitment, Tournament, Scholarship, Sponsorship
    title: str
    organization: str
    location: str
    deadline: str  # YYYY-MM-DD
    ageCategories: List[str] = Field(default_list=[], alias="age_categories")
    summary: str
    reviewed: bool = True

    class Config:
        populate_by_name = True
        from_attributes = True


class OpportunityCreate(OpportunityBase):
    id: Optional[str] = None


class OpportunityResponse(OpportunityBase):
    id: str
    created_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        from_attributes = True


class ApplicationCreate(BaseModel):
    athlete_slug: str = Field(..., alias="slug")
    opportunity_id: str = Field(..., alias="listingId")

    class Config:
        populate_by_name = True


class ApplicationStatusUpdate(BaseModel):
    status: str  # New, Shortlisted, Declined


class ApplicationResponse(BaseModel):
    id: int
    athlete_slug: str = Field(..., alias="slug")
    opportunity_id: str = Field(..., alias="listingId")
    status: str
    applied_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        from_attributes = True
