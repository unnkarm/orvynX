from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class DeliveryReadingSchema(BaseModel):
    delivery: int
    head: float        # head displacement, % of body height
    frontFoot: float = Field(..., alias="front_foot")   # % of body height
    kneeAngle: float = Field(..., alias="knee_angle")   # degrees at set-up
    torsoLean: float = Field(..., alias="torso_lean")   # degrees from vertical at front-foot landing
    isOutlier: bool = Field(default=False, alias="is_outlier")

    class Config:
        populate_by_name = True


class AnalysisSummarySchema(BaseModel):
    clip: str
    totalDeliveries: int = Field(..., alias="total_deliveries")
    averageHeadMovement: float = Field(..., alias="average_head_movement")
    stanceSpread: float = Field(..., alias="stance_spread")
    flaggedDeliveriesCount: int = Field(..., alias="flagged_deliveries_count")
    techniqueConsistencyScore: float = Field(default=85.0, alias="technique_consistency_score")

    class Config:
        populate_by_name = True


class PoseAnalysisRequest(BaseModel):
    clip_name: Optional[str] = "Batting net session"
    video_url: Optional[str] = None
    athlete_id: Optional[int] = None


class AnalysisResponse(BaseModel):
    id: str
    clip: str
    status: str
    summary: AnalysisSummarySchema
    deliveries: List[DeliveryReadingSchema]
    jointLandmarks: Optional[Dict[str, Any]] = Field(default_dict={}, alias="joint_landmarks")
    mlInsights: Optional[Dict[str, Any]] = Field(default_dict={}, alias="ml_insights")
    created_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        from_attributes = True
