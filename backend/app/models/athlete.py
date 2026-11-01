from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class AthleteProfile(Base):
    __tablename__ = "athletes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    name = Column(String(255), index=True, nullable=False)
    age = Column(Integer, nullable=False)
    age_category = Column(String(50), index=True, nullable=False)  # Under 14, Under 16, Under 19, Under 23, Senior
    location = Column(String(255), index=True, nullable=False)
    role = Column(String(50), index=True, nullable=False)  # Batter, Bowler, All-rounder, Wicketkeeper
    batting_style = Column(String(100), index=True, nullable=False)
    bowling_style = Column(String(100), index=True, nullable=False)
    level = Column(String(50), index=True, nullable=False)  # School, Club, District, State, Academy, Professional
    
    # JSON lists
    teams = Column(JSON, default=list)  # list of strings
    tournaments = Column(JSON, default=list)  # list of strings
    
    # Statistics
    matches = Column(Integer, default=0)
    runs = Column(Integer, default=0, index=True)
    batting_avg = Column(Float, default=0.0, index=True)
    strike_rate = Column(Float, default=0.0, index=True)
    wickets = Column(Integer, default=0, index=True)
    economy = Column(Float, default=0.0)
    
    bio = Column(Text, default="")
    followers = Column(Integer, default=0, index=True)
    avatar_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", back_populates="athlete_profile")
    career = relationship("CareerEntry", back_populates="athlete", cascade="all, delete-orphan", order_by="desc(CareerEntry.from_year)")
    achievements = relationship("Achievement", back_populates="athlete", cascade="all, delete-orphan", order_by="desc(Achievement.year)")


class CareerEntry(Base):
    __tablename__ = "career_entries"

    id = Column(Integer, primary_key=True, index=True)
    athlete_id = Column(Integer, ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    team = Column(String(255), nullable=False)
    kind = Column(String(50), nullable=False)  # Club, Academy, School, District, State
    from_year = Column(Integer, nullable=False)
    to_year = Column(String(20), nullable=False)  # e.g. "2023" or "Present"
    note = Column(String(500), nullable=True)

    athlete = relationship("AthleteProfile", back_populates="career")


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    athlete_id = Column(Integer, ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    year = Column(Integer, nullable=False)
    issuer = Column(String(255), nullable=False)
    verified = Column(Boolean, default=False, index=True)
    certificate_url = Column(String(500), nullable=True)

    athlete = relationship("AthleteProfile", back_populates="achievements")
