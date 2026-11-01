import os
import uuid
import logging
from typing import Dict, Any, Optional
import cloudinary
import cloudinary.uploader
from app.core.config import settings

logger = logging.getLogger(__name__)


class CloudinaryService:
    def __init__(self):
        self.is_configured = False
        if settings.CLOUDINARY_CLOUD_NAME and settings.CLOUDINARY_API_KEY and settings.CLOUDINARY_API_SECRET:
            cloudinary.config(
                cloud_name=settings.CLOUDINARY_CLOUD_NAME,
                api_key=settings.CLOUDINARY_API_KEY,
                api_secret=settings.CLOUDINARY_API_SECRET,
                secure=True,
            )
            self.is_configured = True
            logger.info("Cloudinary configured successfully.")
        elif settings.CLOUDINARY_URL:
            cloudinary.config(cloudinary_url=settings.CLOUDINARY_URL, secure=True)
            self.is_configured = True
            logger.info("Cloudinary configured via CLOUDINARY_URL.")
        else:
            logger.info("Cloudinary credentials not provided. Using local file storage fallback.")
            os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    def upload_file(
        self,
        file_bytes: bytes,
        filename: str,
        folder: str = "orvyn_media",
        resource_type: str = "auto"
    ) -> Dict[str, Any]:
        """
        Uploads a media file (image, video, certificate) to Cloudinary or local storage fallback.
        """
        ext = os.path.splitext(filename)[1].lower() or ".bin"
        unique_name = f"{uuid.uuid4().hex}{ext}"

        if self.is_configured:
            try:
                result = cloudinary.uploader.upload(
                    file_bytes,
                    folder=folder,
                    resource_type=resource_type,
                    public_id=os.path.splitext(unique_name)[0],
                    overwrite=True,
                )
                return {
                    "url": result.get("secure_url") or result.get("url"),
                    "public_id": result.get("public_id"),
                    "format": result.get("format"),
                    "resource_type": result.get("resource_type"),
                    "storage": "cloudinary",
                }
            except Exception as e:
                logger.error(f"Cloudinary upload failed: {e}. Falling back to local storage.")

        # Local storage fallback
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        local_path = os.path.join(settings.UPLOAD_DIR, unique_name)
        with open(local_path, "wb") as f:
            f.write(file_bytes)

        return {
            "url": f"/media/{unique_name}",
            "public_id": unique_name,
            "format": ext.lstrip("."),
            "resource_type": resource_type,
            "storage": "local",
            "local_path": local_path,
        }

    def delete_file(self, public_id: str, resource_type: str = "image") -> bool:
        """Deletes a file from Cloudinary or local storage."""
        if self.is_configured:
            try:
                res = cloudinary.uploader.destroy(public_id, resource_type=resource_type)
                return res.get("result") == "ok"
            except Exception as e:
                logger.error(f"Cloudinary deletion failed: {e}")

        # Local fallback deletion
        local_path = os.path.join(settings.UPLOAD_DIR, public_id)
        if os.path.exists(local_path):
            try:
                os.remove(local_path)
                return True
            except Exception as e:
                logger.error(f"Local file deletion error: {e}")
        return False


cloudinary_service = CloudinaryService()
