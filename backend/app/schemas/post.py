from datetime import datetime
from typing import Optional
from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class PostCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    authorSlug: str = Field(..., validation_alias=AliasChoices("authorSlug", "author_slug"))
    kind: str  # Match highlight, Training update, Milestone, Update
    body: str
    media_url: Optional[str] = None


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
