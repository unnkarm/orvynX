from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base


class ScoutProfile(Base):
    __tablename__ = "scout_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    designation = Column(String(100), default="Talent Scout", nullable=False)
    organization = Column(String(255), nullable=True)
    sports_covered = Column(JSON, default=list)  # e.g. ["Cricket"]
    location = Column(String(255), default="India", nullable=False)
    experience_years = Column(Integer, default=0)
    accreditations = Column(String(255), nullable=True)
    bio = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="scout_profile")


class ScoutShortlist(Base):
    __tablename__ = "scout_shortlists"

    id = Column(Integer, primary_key=True, index=True)
    scout_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    athlete_slug = Column(String(100), nullable=False, index=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (UniqueConstraint("scout_user_id", "athlete_slug", name="uq_scout_athlete_shortlist"),)


class ContactRequest(Base):
    __tablename__ = "contact_requests"

    id = Column(Integer, primary_key=True, index=True)
    sender_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    athlete_slug = Column(String(100), nullable=False, index=True)
    subject = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(50), default="Pending", index=True)  # Pending, Accepted, Declined
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
