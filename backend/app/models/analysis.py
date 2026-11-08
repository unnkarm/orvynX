from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base


class VideoUpload(Base):
    __tablename__ = "video_uploads"

    id = Column(String(50), primary_key=True, index=True)
    athlete_id = Column(Integer, ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    storage_reference = Column(String(500), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_size = Column(Integer, default=0)
    duration = Column(Float, default=0.0)
    frame_rate = Column(Float, default=0.0)
    width = Column(Integer, default=0)
    height = Column(Integer, default=0)
    camera_angle = Column(String(50), default="side_on")
    upload_status = Column(String(50), default="uploaded", index=True)
    is_private = Column(Boolean, default=True)
    upload_metadata = Column("metadata", JSON, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    athlete = relationship("AthleteProfile", back_populates="video_uploads")
    analyses = relationship("PerformanceAnalysis", back_populates="video_upload", cascade="all, delete-orphan")


class PerformanceAnalysis(Base):
    __tablename__ = "performance_analyses"

    id = Column(String(50), primary_key=True, index=True)
    video_id = Column(String(50), ForeignKey("video_uploads.id", ondelete="CASCADE"), nullable=False, index=True)
    athlete_id = Column(Integer, ForeignKey("athletes.id", ondelete="CASCADE"), nullable=False, index=True)
    processing_status = Column(String(50), default="queued", index=True)
    model_version = Column(String(100), default="orvyn-pose-v1")
    processing_started_at = Column(DateTime, nullable=True)
    processing_completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    result = Column(JSON, default=dict)
    landmarks = Column(JSON, default=dict)

    __table_args__ = (UniqueConstraint("video_id", name="uq_performance_analysis_video"),)

    video_upload = relationship("VideoUpload", back_populates="analyses")
    athlete = relationship("AthleteProfile", back_populates="performance_analyses")
    pose_frames = relationship("PoseFrame", back_populates="analysis", cascade="all, delete-orphan")
    movement_metrics = relationship("MovementMetric", back_populates="analysis", cascade="all, delete-orphan")


class PoseFrame(Base):
    __tablename__ = "pose_frames"

    id = Column(String(50), primary_key=True, index=True)
    analysis_id = Column(String(50), ForeignKey("performance_analyses.id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp = Column(Float, default=0.0)
    frame_number = Column(Integer, default=0)
    landmark_data = Column(JSON, default=dict)
    detection_quality = Column(Float, default=0.0)

    analysis = relationship("PerformanceAnalysis", back_populates="pose_frames")


class MovementMetric(Base):
    __tablename__ = "movement_metrics"

    id = Column(String(50), primary_key=True, index=True)
    analysis_id = Column(String(50), ForeignKey("performance_analyses.id", ondelete="CASCADE"), nullable=False, index=True)
    metric_name = Column(String(100), nullable=False, index=True)
    metric_value = Column(Float, default=0.0)
    unit = Column(String(50), default="%")
    timestamp = Column(Float, default=0.0)
    confidence = Column(Float, default=0.0)
    availability_status = Column(String(50), default="available")
    details = Column(JSON, default=dict)

    analysis = relationship("PerformanceAnalysis", back_populates="movement_metrics")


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
