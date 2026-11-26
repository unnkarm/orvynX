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
    avatar_url = Column(String(500), nullable=True)
    location = Column(String(255), index=True, nullable=False)
    date_of_birth = Column(String(50), nullable=True)
    age = Column(Integer, nullable=False, default=18)
    age_category = Column(String(50), index=True, nullable=False, default="Under 19")  # Under 14, Under 16, Under 19, Under 23, Senior
    gender = Column(String(50), nullable=True)  # Male, Female, Other, Prefer not to say
    show_age = Column(Boolean, default=True)
    show_dob = Column(Boolean, default=False)
    visibility = Column(String(50), default="public", index=True)  # public, scouts_only, private
    open_to_opportunities = Column(Boolean, default=False, nullable=False)
    bio = Column(Text, default="")
    primary_sport = Column(String(50), default="Cricket", index=True)
    level = Column(String(50), index=True, nullable=False, default="Club")  # Amateur, School, Club, Academy, University, District, State, National, Professional, Other
    current_team = Column(String(255), nullable=True)
    
    # Cricket Specific Identity
    role = Column(String(50), index=True, nullable=False, default="Batter")  # Batter, Bowler, All-rounder, Wicketkeeper
    batting_style = Column(String(100), index=True, nullable=False, default="Right-hand bat")
    bowling_style = Column(String(100), index=True, nullable=False, default="Does not bowl")
    primary_format = Column(String(50), default="T20")  # Test, ODI, T20, Multi-format, Other
    years_of_experience = Column(Integer, default=0)
    preferred_position = Column(String(100), nullable=True)  # e.g. "Top-order batter (1-3)", "Middle-order (4-6)"

    # JSON lists
    teams = Column(JSON, default=list)  # list of strings
    tournaments = Column(JSON, default=list)  # list of strings
    
    # Performance Statistics
    matches = Column(Integer, default=0)
    runs = Column(Integer, default=0, index=True)
    batting_avg = Column(Float, default=0.0, index=True)
    strike_rate = Column(Float, default=0.0, index=True)
    highest_score = Column(String(50), nullable=True)  # e.g. "124*"
    wickets = Column(Integer, default=0, index=True)
    bowling_avg = Column(Float, default=0.0)
    economy = Column(Float, default=0.0)
    best_bowling = Column(String(50), nullable=True)  # e.g. "5/24"
    catches = Column(Integer, default=0)
    stumpings = Column(Integer, default=0)
    stats_source = Column(String(255), default="Self-reported")
    stats_verified = Column(Boolean, default=False, index=True)

    followers = Column(Integer, default=0, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", back_populates="athlete_profile")
    career = relationship("CareerEntry", back_populates="athlete", cascade="all, delete-orphan", order_by="desc(CareerEntry.from_year)")
    achievements = relationship("Achievement", back_populates="athlete", cascade="all, delete-orphan", order_by="desc(Achievement.year)")
    media = relationship("AthleteMedia", back_populates="athlete", cascade="all, delete-orphan", order_by="desc(AthleteMedia.created_at)")
    video_uploads = relationship("VideoUpload", back_populates="athlete", cascade="all, delete-orphan", order_by="desc(VideoUpload.created_at)")
    performance_analyses = relationship("PerformanceAnalysis", back_populates="athlete", cascade="all, delete-orphan", order_by="desc(PerformanceAnalysis.created_at)")
    analyses = relationship("VideoAnalysis", back_populates="athlete", cascade="all, delete-orphan", order_by="desc(VideoAnalysis.created_at)")
    match_records = relationship("MatchRecord", cascade="all, delete-orphan")


class CareerEntry(Base):
    __tablename__ = "career_entries"

    id = Column(Integer, primary_key=True, index=True)
    athlete_id = Column(Integer, ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    team = Column(String(255), nullable=False)
    kind = Column(String(50), nullable=False)  # Club, Academy, School, District, State, University, National
    role_in_team = Column(String(100), nullable=True)  # Player, Captain, Vice-Captain, etc.
    from_year = Column(Integer, nullable=False)
    to_year = Column(String(20), nullable=False)  # e.g. "2023" or "Present"
    note = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    athlete = relationship("AthleteProfile", back_populates="career")


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    athlete_id = Column(Integer, ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), default="Tournament participation")  # Award, Record, Team achievement, Certification, Milestone
    year = Column(Integer, nullable=False)
    issuer = Column(String(255), nullable=False)
    verified = Column(Boolean, default=False, index=True)
    certificate_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    athlete = relationship("AthleteProfile", back_populates="achievements")


class AthleteMedia(Base):
    __tablename__ = "athlete_media"

    id = Column(Integer, primary_key=True, index=True)
    athlete_id = Column(Integer, ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    media_type = Column(String(50), default="image")  # image, video
    category = Column(String(50), default="match_photo")  # profile_photo, match_photo, highlight_video, certificate
    url = Column(String(500), nullable=False)
    title = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    is_public = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    athlete = relationship("AthleteProfile", back_populates="media")
