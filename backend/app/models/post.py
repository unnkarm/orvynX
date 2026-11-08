from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base


class Post(Base):
    __tablename__ = "posts"

    id = Column(String(50), primary_key=True, index=True)
    author_slug = Column(String(100), index=True, nullable=False)
    kind = Column(String(50), index=True, nullable=False)  # Match highlight, Training update, Milestone, Update
    body = Column(Text, nullable=False)
    media_url = Column(String(500), nullable=True)
    likes_count = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    shares_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    likes = relationship("PostLike", back_populates="post", cascade="all, delete-orphan")
    post_comments = relationship("PostComment", back_populates="post", cascade="all, delete-orphan")


class PostLike(Base):
    __tablename__ = "post_likes"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(String(50), ForeignKey("posts.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    athlete_slug = Column(String(100), index=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (UniqueConstraint("post_id", "athlete_slug", name="uq_post_athlete_like"),)

    post = relationship("Post", back_populates="likes")


class PostComment(Base):
    __tablename__ = "post_comments"

    id = Column(String(50), primary_key=True, index=True)
    post_id = Column(String(50), ForeignKey("posts.id", ondelete="CASCADE"), nullable=False, index=True)
    athlete_slug = Column(String(100), ForeignKey("athletes.slug", ondelete="CASCADE"), nullable=False, index=True)
    body = Column(String(1000), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    post = relationship("Post", back_populates="post_comments")


class AthleteFollow(Base):
    __tablename__ = "athlete_follows"

    id = Column(Integer, primary_key=True, index=True)
    follower_slug = Column(String(100), ForeignKey("athletes.slug", ondelete="CASCADE"), nullable=False, index=True)
    followed_slug = Column(String(100), ForeignKey("athletes.slug", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    __table_args__ = (
        UniqueConstraint("follower_slug", "followed_slug", name="uq_athlete_follow"),
    )


class AthleteActivity(Base):
    __tablename__ = "athlete_activities"

    id = Column(String(50), primary_key=True, index=True)
    athlete_slug = Column(String(100), ForeignKey("athletes.slug", ondelete="CASCADE"), nullable=False, index=True)
    activity_type = Column(String(50), nullable=False, index=True)
    target_id = Column(String(50), nullable=True)
    summary = Column(String(500), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
