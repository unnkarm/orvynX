from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class DeliveryReadingSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    delivery: int
    head: float        # head displacement, % of body height
    frontFoot: float = Field(..., validation_alias=AliasChoices("frontFoot", "front_foot"))
    kneeAngle: float = Field(..., validation_alias=AliasChoices("kneeAngle", "knee_angle"))
    torsoLean: float = Field(..., validation_alias=AliasChoices("torsoLean", "torso_lean"))
    isOutlier: bool = Field(default=False, validation_alias=AliasChoices("isOutlier", "is_outlier"))


class AnalysisSummarySchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    clip: str
    totalDeliveries: int = Field(..., validation_alias=AliasChoices("totalDeliveries", "total_deliveries"))
    averageHeadMovement: float = Field(..., validation_alias=AliasChoices("averageHeadMovement", "average_head_movement"))
    stanceSpread: float = Field(..., validation_alias=AliasChoices("stanceSpread", "stance_spread"))
    flaggedDeliveriesCount: int = Field(..., validation_alias=AliasChoices("flaggedDeliveriesCount", "flagged_deliveries_count"))
    techniqueConsistencyScore: float = Field(default=85.0, validation_alias=AliasChoices("techniqueConsistencyScore", "technique_consistency_score"))


class PoseAnalysisRequest(BaseModel):
    clip_name: Optional[str] = "Batting net session"
    video_url: Optional[str] = None
    athlete_id: Optional[int] = None


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    id: str
    clip: str
    status: str
    summary: AnalysisSummarySchema
    deliveries: List[DeliveryReadingSchema]
    jointLandmarks: Optional[Dict[str, Any]] = Field(default_factory=dict, validation_alias=AliasChoices("jointLandmarks", "joint_landmarks"))
    mlInsights: Optional[Dict[str, Any]] = Field(default_factory=dict, validation_alias=AliasChoices("mlInsights", "ml_insights"))
    created_at: Optional[datetime] = None
