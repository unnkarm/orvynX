from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class OrganizationProfileBase(BaseModel):
    name: str = Field(..., min_length=2)
    org_type: str = Field(default="Academy")
    sports_supported: List[str] = Field(default_factory=lambda: ["Cricket"])
    location: str = Field(default="India")
    contact_person: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    website: Optional[str] = None
    verification_status: str = Field(default="Verified")
    about: Optional[str] = ""


class OrganizationProfileCreate(OrganizationProfileBase):
    pass


class OrganizationProfileUpdate(BaseModel):
    name: Optional[str] = None
    org_type: Optional[str] = None
    sports_supported: Optional[List[str]] = None
    location: Optional[str] = None
    contact_person: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    website: Optional[str] = None
    verification_status: Optional[str] = None
    about: Optional[str] = None


class StaffMemberCreate(BaseModel):
    email: str
    role_in_org: str = Field(default="staff", pattern="^(admin|recruiter|coach|staff)$")


class StaffMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    user_id: int
    name: Optional[str] = None
    email: Optional[str] = None
    role_in_org: str
    created_at: Optional[datetime] = None


class OrganizationProfileResponse(OrganizationProfileBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    staff_count: Optional[int] = 0
    opportunities_count: Optional[int] = 0
