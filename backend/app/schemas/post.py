from datetime import datetime
from typing import Optional
from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class PostCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    authorSlug: Optional[str] = Field(default=None, validation_alias=AliasChoices("authorSlug", "author_slug"))
    kind: str  # Match highlight, Training update, Milestone, Update
    body: str = Field(default="", max_length=3000)
    media_url: Optional[str] = None


class CommentCreate(BaseModel):
    body: str = Field(..., min_length=1, max_length=1000)


class CommentResponse(BaseModel):
    id: str
    post_id: str
    athlete_slug: str
    athlete_name: str
    body: str
    created_at: datetime


class FollowResponse(BaseModel):
    followed: bool
    athlete_slug: str
    followers_count: int


class ActivityResponse(BaseModel):
    id: str
    athlete_slug: str
    activity_type: str
    target_id: Optional[str] = None
    summary: str
    created_at: datetime


class PostResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    id: str
    authorSlug: str = Field(..., validation_alias=AliasChoices("authorSlug", "author_slug"))
    kind: str
    body: str
    when: str
    likes: int = Field(default=0, validation_alias=AliasChoices("likes", "likes_count"))
    comments: int = Field(default=0, validation_alias=AliasChoices("comments", "comments_count"))
    shares: int = Field(default=0, validation_alias=AliasChoices("shares", "shares_count"))
    media_url: Optional[str] = None
    created_at: Optional[datetime] = None


class LikeToggleResponse(BaseModel):
    post_id: str
    liked: bool
    likes_count: int
