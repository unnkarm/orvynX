"""Base database declaration and model imports for Alembic discovery."""
from app.core.database import Base
from app.models.user import User
from app.models.athlete import AthleteProfile, CareerEntry, Achievement
from app.models.opportunity import Opportunity, Application
from app.models.post import AthleteActivity, AthleteFollow, Post, PostComment, PostLike
from app.models.analysis import MovementMetric, PerformanceAnalysis, PoseFrame, VideoAnalysis, VideoUpload

__all__ = [
    "Base",
    "User",
    "AthleteProfile",
    "CareerEntry",
    "Achievement",
    "Opportunity",
    "Application",
    "Post",
    "PostLike",
    "PostComment",
    "AthleteFollow",
    "AthleteActivity",
    "VideoAnalysis",
    "VideoUpload",
    "PerformanceAnalysis",
    "PoseFrame",
    "MovementMetric",
]
