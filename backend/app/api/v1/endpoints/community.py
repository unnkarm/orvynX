import os
import uuid
from datetime import datetime, timezone
from typing import Any, List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.athlete import AthleteMedia, AthleteProfile
from app.models.post import AthleteActivity, AthleteFollow, Post, PostComment, PostLike
from app.models.user import User
from app.schemas.post import (
    ActivityResponse,
    CommentCreate,
    CommentResponse,
    FollowResponse,
    LikeToggleResponse,
    PostCreate,
    PostResponse,
)
from app.services.cloudinary_service import cloudinary_service

router = APIRouter()
MEDIA_LIMIT = 25 * 1024 * 1024
ALLOWED_MEDIA = {
    ".jpg": "image",
    ".jpeg": "image",
    ".png": "image",
    ".webp": "image",
    ".mp4": "video",
    ".mov": "video",
}


def _human_when(dt: Optional[datetime]) -> str:
    if not dt:
        return "Recently"
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    seconds = (datetime.now(timezone.utc) - dt).total_seconds()
    if seconds < 60:
        return "Just now"
    if seconds < 3600:
        return f"{int(seconds // 60)}m ago"
    if seconds < 86400:
        return f"{int(seconds // 3600)}h ago"
    if seconds < 172800:
        return "Yesterday"
    return f"{int(seconds // 86400)} days ago"


def _format_post(post: Post) -> dict:
    return {
        "id": post.id,
        "authorSlug": post.author_slug,
        "kind": post.kind,
        "body": post.body,
        "when": _human_when(post.created_at),
        "likes": post.likes_count or 0,
        "comments": post.comments_count or 0,
        "shares": post.shares_count or 0,
        "media_url": post.media_url,
        "created_at": post.created_at,
    }


def _current_athlete(user: User, db: Session) -> AthleteProfile:
    athlete = db.query(AthleteProfile).filter(AthleteProfile.user_id == user.id).first()
    if user.role != "athlete" or not athlete:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This action is available to athlete accounts.")
    return athlete


def _record_activity(db: Session, athlete_slug: str, activity_type: str, target_id: Optional[str], summary: str) -> None:
    db.add(AthleteActivity(
        id=f"act-{uuid.uuid4().hex}",
        athlete_slug=athlete_slug,
        activity_type=activity_type,
        target_id=target_id,
        summary=summary,
    ))


@router.get("/posts", response_model=List[PostResponse])
def get_feed_posts(
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
) -> Any:
    posts = db.query(Post).order_by(Post.created_at.desc()).limit(limit).all()
    return [_format_post(post) for post in posts]


@router.get("/feed", response_model=List[PostResponse])
def get_following_feed(
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    athlete = _current_athlete(current_user, db)
    followed_slugs = db.query(AthleteFollow.followed_slug).filter(
        AthleteFollow.follower_slug == athlete.slug
    )
    posts = db.query(Post).filter(
        or_(Post.author_slug == athlete.slug, Post.author_slug.in_(followed_slugs))
    ).order_by(Post.created_at.desc()).limit(limit).all()
    return [_format_post(post) for post in posts]


@router.post("/posts", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(
    post_in: PostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    body = post_in.body.strip()
    if not body and not post_in.media_url:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="A post needs text or media.")
    athlete = _current_athlete(current_user, db)
    author_slug = athlete.slug
    if post_in.media_url and not db.query(AthleteMedia.id).filter(
        AthleteMedia.athlete_id == athlete.id,
        AthleteMedia.url == post_in.media_url,
    ).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Upload media to your athlete account before attaching it.")

    post = Post(
        id=f"p-{uuid.uuid4().hex}",
        author_slug=author_slug,
        kind=post_in.kind,
        body=body,
        media_url=post_in.media_url,
        likes_count=0,
        comments_count=0,
        shares_count=0,
    )
    db.add(post)
    _record_activity(db, author_slug, "post", post.id, f"Shared a {post.kind.lower()}.")
    db.commit()
    db.refresh(post)
    return _format_post(post)


@router.post("/posts/{post_id}/like", response_model=LikeToggleResponse)
def toggle_like_post(
    post_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    athlete = _current_athlete(current_user, db)
    acting_slug = athlete.slug

    existing = db.query(PostLike).filter(
        PostLike.post_id == post_id,
        PostLike.athlete_slug == acting_slug,
    ).first()
    if existing:
        db.delete(existing)
        post.likes_count = max(0, (post.likes_count or 1) - 1)
        liked = False
    else:
        db.add(PostLike(post_id=post_id, athlete_slug=acting_slug, user_id=current_user.id))
        post.likes_count = (post.likes_count or 0) + 1
        liked = True
    db.commit()
    db.refresh(post)
    return {"post_id": post.id, "liked": liked, "likes_count": post.likes_count}


@router.get("/posts/{post_id}/comments", response_model=List[CommentResponse])
def list_comments(post_id: str, db: Session = Depends(get_db)) -> Any:
    if not db.query(Post.id).filter(Post.id == post_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    comments = db.query(PostComment, AthleteProfile.name).join(
        AthleteProfile, AthleteProfile.slug == PostComment.athlete_slug
    ).filter(PostComment.post_id == post_id).order_by(PostComment.created_at.asc()).all()
    return [
        {
            "id": comment.id,
            "post_id": comment.post_id,
            "athlete_slug": comment.athlete_slug,
            "athlete_name": name,
            "body": comment.body,
            "created_at": comment.created_at,
        }
        for comment, name in comments
    ]


@router.post("/posts/{post_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    post_id: str,
    comment_in: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    athlete = _current_athlete(current_user, db)
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    body = comment_in.body.strip()
    if not body:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Comment cannot be empty.")
    comment = PostComment(
        id=f"c-{uuid.uuid4().hex}",
        post_id=post.id,
        athlete_slug=athlete.slug,
        body=body,
    )
    post.comments_count = (post.comments_count or 0) + 1
    db.add(comment)
    _record_activity(db, athlete.slug, "comment", post.id, f"Commented on {post.kind.lower()}.")
    db.commit()
    db.refresh(comment)
    return {
        "id": comment.id,
        "post_id": comment.post_id,
        "athlete_slug": athlete.slug,
        "athlete_name": athlete.name,
        "body": comment.body,
        "created_at": comment.created_at,
    }


@router.post("/athletes/{athlete_slug}/follow", response_model=FollowResponse)
def toggle_follow(
    athlete_slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    follower = _current_athlete(current_user, db)
    target = db.query(AthleteProfile).filter(AthleteProfile.slug == athlete_slug).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete not found")
    if target.slug == follower.slug:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot follow your own profile.")
    existing = db.query(AthleteFollow).filter(
        AthleteFollow.follower_slug == follower.slug,
        AthleteFollow.followed_slug == target.slug,
    ).first()
    if existing:
        db.delete(existing)
        target.followers = max(0, (target.followers or 1) - 1)
        followed = False
    else:
        db.add(AthleteFollow(follower_slug=follower.slug, followed_slug=target.slug))
        target.followers = (target.followers or 0) + 1
        followed = True
        _record_activity(db, follower.slug, "follow", target.slug, f"Started following {target.name}.")
    db.commit()
    return {"followed": followed, "athlete_slug": target.slug, "followers_count": target.followers or 0}


@router.get("/follows", response_model=List[str])
def get_my_follows(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    athlete = _current_athlete(current_user, db)
    rows = db.query(AthleteFollow.followed_slug).filter(AthleteFollow.follower_slug == athlete.slug).all()
    return [row[0] for row in rows]


@router.get("/liked-posts", response_model=List[str])
def get_my_liked_posts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    athlete = _current_athlete(current_user, db)
    rows = db.query(PostLike.post_id).filter(PostLike.athlete_slug == athlete.slug).all()
    return [row[0] for row in rows]


@router.get("/activity", response_model=List[ActivityResponse])
def get_athlete_activity(
    athlete_slug: str = Query(...),
    limit: int = Query(30, ge=1, le=100),
    db: Session = Depends(get_db),
) -> Any:
    if not db.query(AthleteProfile.id).filter(AthleteProfile.slug == athlete_slug).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Athlete not found")
    return db.query(AthleteActivity).filter(
        AthleteActivity.athlete_slug == athlete_slug
    ).order_by(AthleteActivity.created_at.desc()).limit(limit).all()


@router.post("/media", status_code=status.HTTP_201_CREATED)
async def upload_athlete_media(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    athlete = _current_athlete(current_user, db)
    ext = os.path.splitext(file.filename or "")[1].lower()
    media_type = ALLOWED_MEDIA.get(ext)
    if not media_type or (file.content_type and not file.content_type.startswith(media_type + "/")):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Upload a JPG, PNG, WebP, MP4 or MOV file.")
    content = await file.read(MEDIA_LIMIT + 1)
    if not content or len(content) > MEDIA_LIMIT:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Media must be smaller than 25MB.")
    result = cloudinary_service.upload_file(
        content,
        file.filename or f"athlete-media{ext}",
        folder="orvyn_athlete_media",
        resource_type="video" if media_type == "video" else "image",
    )
    media = AthleteMedia(
        athlete_id=athlete.id,
        media_type=media_type,
        category="highlight_video" if media_type == "video" else "match_photo",
        url=result["url"],
        is_public=True,
    )
    db.add(media)
    db.commit()
    db.refresh(media)
    return {"id": media.id, "url": media.url, "media_type": media.media_type}
