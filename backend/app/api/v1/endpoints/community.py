import time
import uuid
from datetime import datetime, timezone
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user_optional, get_db
from app.models.post import Post, PostLike
from app.models.user import User
from app.schemas.post import LikeToggleResponse, PostCreate, PostResponse

router = APIRouter()


def _human_when(dt: Optional[datetime]) -> str:
    """Format human readable relative time string."""
    if not dt:
        return "Recently"
    now = datetime.now(timezone.utc)
    # Ensure timezone aware
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    diff = now - dt
    seconds = diff.total_seconds()
    if seconds < 60:
        return "Just now"
    if seconds < 3600:
        return f"{int(seconds // 60)}m ago"
    if seconds < 86400:
        return f"{int(seconds // 3600)}h ago"
    if seconds < 172800:
        return "Yesterday"
    return f"{int(seconds // 86400)} days ago"


def _format_post(p: Post) -> dict:
    return {
        "id": p.id,
        "authorSlug": p.author_slug,
        "kind": p.kind,
        "body": p.body,
        "when": _human_when(p.created_at),
        "likes": p.likes_count or 0,
        "comments": p.comments_count or 0,
        "shares": p.shares_count or 0,
        "media_url": p.media_url,
        "created_at": p.created_at,
    }


@router.get("/posts", response_model=List[PostResponse])
def get_feed_posts(
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
) -> Any:
    """Get the community feed posts sorted newest first."""
    posts = db.query(Post).order_by(Post.created_at.desc()).limit(limit).all()
    return [_format_post(p) for p in posts]


@router.post("/posts", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(
    post_in: PostCreate,
    db: Session = Depends(get_db),
) -> Any:
    """Create a new community update, match highlight, or milestone."""
    post_id = f"p-{int(time.time() * 1000)}"
    post = Post(
        id=post_id,
        author_slug=post_in.authorSlug,
        kind=post_in.kind,
        body=post_in.body.strip(),
        media_url=post_in.media_url,
        likes_count=0,
        comments_count=0,
        shares_count=0,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return _format_post(post)


@router.post("/posts/{post_id}/like", response_model=LikeToggleResponse)
def toggle_like_post(
    post_id: str,
    athlete_slug: str = Query(..., description="Athlete slug toggling the like"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> Any:
    """Toggle a like on a post."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    existing_like = db.query(PostLike).filter(
        PostLike.post_id == post_id,
        PostLike.athlete_slug == athlete_slug,
    ).first()

    if existing_like:
        db.delete(existing_like)
        post.likes_count = max(0, (post.likes_count or 1) - 1)
        liked = False
    else:
        new_like = PostLike(
            post_id=post_id,
            athlete_slug=athlete_slug,
            user_id=current_user.id if current_user else None,
        )
        db.add(new_like)
        post.likes_count = (post.likes_count or 0) + 1
        liked = True

    db.commit()
    db.refresh(post)

    return {
        "post_id": post.id,
        "liked": liked,
        "likes_count": post.likes_count,
    }
