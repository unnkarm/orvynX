from typing import Any
from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from app.services.cloudinary_service import cloudinary_service

router = APIRouter()


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_media(
    file: UploadFile = File(...),
    folder: str = Form("orvyn_uploads"),
    resource_type: str = Form("auto"),
) -> Any:
    """
    Upload an image, certificate document, or video to Cloudinary (or local media storage).
    Returns the public URL, format, and storage provider.
    """
    if not file:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file provided")

    file_bytes = await file.read()
    result = cloudinary_service.upload_file(
        file_bytes=file_bytes,
        filename=file.filename or "media",
        folder=folder,
        resource_type=resource_type,
    )
    return result
