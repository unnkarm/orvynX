from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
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


class VideoUploadCreate(BaseModel):
    camera_angle: Literal["side_on", "front_on", "other"] = "side_on"
    clip_name: Optional[str] = "Batting net session"
    is_private: bool = True


class VideoUploadResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    id: str
    athlete_id: int
    original_filename: str
    camera_angle: str
    upload_status: str
    file_size: Optional[int] = 0
    duration: Optional[float] = 0.0
    frame_rate: Optional[float] = 0.0
    width: Optional[int] = 0
    height: Optional[int] = 0
    created_at: Optional[datetime] = None
    latest_analysis_id: Optional[str] = None
    latest_analysis_status: Optional[str] = None


class PerformanceAnalysisResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    id: str
    video_id: str
    athlete_id: int
    processing_status: str
    model_version: str
    result: Optional[Dict[str, Any]] = Field(default_factory=dict)
    landmarks: Optional[Dict[str, Any]] = Field(default_factory=dict)
    frames: List[Dict[str, Any]] = Field(default_factory=list)
    metrics: List[Dict[str, Any]] = Field(default_factory=list)
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None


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
