from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base


class Opportunity(Base):
    __tablename__ = "opportunities"

    id = Column(String(50), primary_key=True, index=True)
    type = Column(String(50), index=True, nullable=False)  # Trial, Academy admission, Club recruitment, Tournament, Scholarship, Sponsorship
    title = Column(String(255), nullable=False)
    organization = Column(String(255), index=True, nullable=False)
    location = Column(String(255), index=True, nullable=False)
    deadline = Column(String(20), index=True, nullable=False)  # YYYY-MM-DD
    age_categories = Column(JSON, default=list)  # list of strings: ["Under 16", "Under 19"]
    summary = Column(Text, nullable=False)
    reviewed = Column(Boolean, default=True, index=True)  # sponsorships reviewed before going live
    created_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    organization_id = Column(Integer, ForeignKey("organization_profiles.id", ondelete="SET NULL"), nullable=True, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    applications = relationship("Application", back_populates="opportunity", cascade="all, delete-orphan")
    organization_rel = relationship("OrganizationProfile", back_populates="opportunities")


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    opportunity_id = Column(String(50), ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False, index=True)
    athlete_slug = Column(String(100), index=True, nullable=False)
    athlete_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    status = Column(String(50), default="New", index=True)  # New, Shortlisted, Declined
    applied_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (UniqueConstraint("opportunity_id", "athlete_slug", name="uq_app_opp_athlete"),)

    # Relationships
    opportunity = relationship("Opportunity", back_populates="applications")
    athlete_user = relationship("User")
