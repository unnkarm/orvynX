from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class PostCreate(BaseModel):
    authorSlug: str = Field(..., alias="author_slug")
    kind: str  # Match highlight, Training update, Milestone, Update
    body: str
    media_url: Optional[str] = None

    class Config:
        populate_by_name = True


class PostResponse(BaseModel):
    id: str
    authorSlug: str = Field(..., alias="author_slug")
    kind: str
    body: str
    when: str
    likes: int = Field(default=0, alias="likes_count")
    comments: int = Field(default=0, alias="comments_count")
    shares: int = Field(default=0, alias="shares_count")
    media_url: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        from_attributes = True


class LikeToggleResponse(BaseModel):
    post_id: str
    liked: bool
    likes_count: int
