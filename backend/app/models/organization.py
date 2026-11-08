from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base


class OrganizationProfile(Base):
    __tablename__ = "organization_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    name = Column(String(255), index=True, nullable=False)
    org_type = Column(String(100), default="Academy", index=True, nullable=False)  # Academy, Club, State Association, School/University, Tournament Organizer, Sponsor
    sports_supported = Column(JSON, default=list)  # ["Cricket"]
    location = Column(String(255), default="India", nullable=False)
    contact_person = Column(String(255), nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(100), nullable=True)
    website = Column(String(255), nullable=True)
    verification_status = Column(String(50), default="Verified", index=True, nullable=False)  # Verified, Pending, Suspended
    about = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="organization_profile")
    members = relationship("OrganizationMember", back_populates="organization", cascade="all, delete-orphan")
    opportunities = relationship("Opportunity", back_populates="organization_rel")


class OrganizationMember(Base):
    __tablename__ = "organization_members"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organization_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    role_in_org = Column(String(50), default="staff", nullable=False)  # admin, recruiter, coach, staff
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (UniqueConstraint("organization_id", "user_id", name="uq_org_user_member"),)

    organization = relationship("OrganizationProfile", back_populates="members")
    user = relationship("User")
