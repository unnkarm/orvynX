import os
import re
from typing import Any
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from app.api.deps import get_current_user
from app.core.config import settings
from app.core.rate_limit import rate_limit
from app.models.user import User
from app.services.cloudinary_service import cloudinary_service

router = APIRouter()

ALLOWED_MEDIA_TYPES = {
    ".jpg": {"image/jpeg"},
    ".jpeg": {"image/jpeg"},
    ".png": {"image/png"},
    ".webp": {"image/webp"},
    ".gif": {"image/gif"},
    ".pdf": {"application/pdf"},
    ".mp4": {"video/mp4"},
    ".mov": {"video/quicktime", "video/mov"},
    ".m4v": {"video/x-m4v", "video/mp4"},
    ".avi": {"video/x-msvideo", "video/avi"},
    ".webm": {"video/webm"},
}
ALLOWED_RESOURCE_TYPES = {"auto", "image", "video", "raw"}
FOLDER_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")
CHUNK_SIZE = 1024 * 1024


@router.post(
    "/upload",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit("media_upload", settings.MEDIA_RATE_LIMIT_MAX_REQUESTS, settings.MEDIA_RATE_LIMIT_WINDOW_SECONDS))],
)
async def upload_media(
    file: UploadFile = File(...),
    folder: str = Form("orvyn_uploads"),
    resource_type: str = Form("auto"),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Upload an image, certificate document, or video clip to Cloudinary (or local media storage).
    Requires authentication and enforces size, folder, and file-type validation.
    """
    if not file:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file provided")

    if not FOLDER_PATTERN.match(folder):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid folder name. Use 1-64 alphanumeric, underscore, or hyphen characters.",
        )

    if resource_type not in ALLOWED_RESOURCE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid resource_type. Choose auto, image, video, or raw.",
        )

    filename = (file.filename or "").replace("\\", "/").split("/")[-1]
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_MEDIA_TYPES or (file.content_type or "").lower() not in ALLOWED_MEDIA_TYPES[ext]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported media type. Allowed: JPG, PNG, WEBP, GIF, PDF, MP4, MOV, M4V, AVI, WEBM.",
        )

    chunks = []
    total_bytes = 0
    try:
        while chunk := await file.read(CHUNK_SIZE):
            total_bytes += len(chunk)
            if total_bytes > settings.MEDIA_MAX_UPLOAD_BYTES:
                raise HTTPException(
                    status_code=getattr(status, "HTTP_413_CONTENT_TOO_LARGE", 413),
                    detail=f"File exceeds the {settings.MEDIA_MAX_UPLOAD_BYTES // (1024 * 1024)}MB upload limit.",
                )
            chunks.append(chunk)
    finally:
        await file.close()

    if total_bytes == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")

    result = cloudinary_service.upload_file(
        file_bytes=b"".join(chunks),
        filename=filename or "media",
        folder=folder,
        resource_type=resource_type,
    )
    return result
