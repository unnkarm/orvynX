from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class VideoAnalysis(Base):
    __tablename__ = "video_analyses"

    id = Column(String(50), primary_key=True, index=True)
    athlete_id = Column(Integer, ForeignKey("athletes.id", ondelete="SET NULL"), nullable=True, index=True)
    clip_name = Column(String(255), nullable=False)
    video_url = Column(String(500), nullable=True)
    status = Column(String(50), default="completed", index=True)  # queued, processing, completed, failed
    
    # Analysis outputs
    deliveries = Column(JSON, default=list)  # list of DeliveryReading dicts
    summary = Column(JSON, default=dict)     # summary metrics
    joint_landmarks = Column(JSON, default=dict)  # extracted pose landmarks for figure rendering
    ml_insights = Column(JSON, default=dict) # ML outlier flags & consistency scores
    
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    athlete = relationship("AthleteProfile", back_populates="analyses")
