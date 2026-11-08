"""Pydantic request and response schemas."""
from app.schemas.token import Token, TokenPayload
from app.schemas.user import UserCreate, UserLogin, UserResponse
from app.schemas.athlete import (
    AthleteCreate,
    AthleteUpdate,
    AthleteResponse,
    CareerEntrySchema,
    AchievementSchema,
    AthleteStatsSchema,
)
from app.schemas.opportunity import (
    OpportunityCreate,
    OpportunityResponse,
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatusUpdate,
)
from app.schemas.post import (
    ActivityResponse,
    CommentCreate,
    CommentResponse,
    FollowResponse,
    PostCreate,
    PostResponse,
    LikeToggleResponse,
)
from app.schemas.analysis import (
    DeliveryReadingSchema,
    AnalysisSummarySchema,
    AnalysisResponse,
    PerformanceAnalysisResponse,
    PoseAnalysisRequest,
    VideoUploadCreate,
    VideoUploadResponse,
)

from app.schemas.scout import (
    ScoutProfileCreate,
    ScoutProfileUpdate,
    ScoutProfileResponse,
    ScoutShortlistCreate,
    ScoutShortlistResponse,
    ContactRequestCreate,
    ContactRequestUpdate,
    ContactRequestResponse,
)
from app.schemas.organization import (
    OrganizationProfileCreate,
    OrganizationProfileUpdate,
    OrganizationProfileResponse,
    StaffMemberCreate,
    StaffMemberResponse,
)

__all__ = [
    "Token",
    "TokenPayload",
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "AthleteCreate",
    "AthleteUpdate",
    "AthleteResponse",
    "CareerEntrySchema",
    "AchievementSchema",
    "AthleteStatsSchema",
    "OpportunityCreate",
    "OpportunityResponse",
    "ApplicationCreate",
    "ApplicationResponse",
    "ApplicationStatusUpdate",
    "PostCreate",
    "PostResponse",
    "LikeToggleResponse",
    "CommentCreate",
    "CommentResponse",
    "FollowResponse",
    "ActivityResponse",
    "DeliveryReadingSchema",
    "AnalysisSummarySchema",
    "AnalysisResponse",
    "PerformanceAnalysisResponse",
    "PoseAnalysisRequest",
    "VideoUploadCreate",
    "VideoUploadResponse",
]
