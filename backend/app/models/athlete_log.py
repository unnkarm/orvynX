from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, JSON, String, Text

from app.core.database import Base


class TrainingSession(Base):
    __tablename__ = "training_sessions"

    id = Column(String(50), primary_key=True, index=True)
    athlete_id = Column(Integer, ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    activity_type = Column(String(30), nullable=False, index=True)
    activity_date = Column(Date, nullable=False, index=True)
    title = Column(String(120), nullable=False)
    duration_minutes = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)


class MatchRecord(Base):
    __tablename__ = "match_records"

    id = Column(String(50), primary_key=True, index=True)
    athlete_id = Column(Integer, ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    played_on = Column(Date, nullable=False, index=True)
    opponent = Column(String(120), nullable=False)
    competition = Column(String(120), nullable=True)
    match_format = Column(String(20), nullable=False)
    innings = Column(JSON, nullable=False, default=list)
    visible_to_scouts = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
