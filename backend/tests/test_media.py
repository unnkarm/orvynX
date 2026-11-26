import io
from app.core.config import settings
from app.services.cloudinary_service import CloudinaryService


def test_local_storage_fallback():
    service = CloudinaryService()
    # Force fallback by ensuring no Cloudinary credentials
    service.is_configured = False

    sample_bytes = b"fake-certificate-image-content"
    res = service.upload_file(sample_bytes, "certificate.png", folder="test_folder", resource_type="image")

    assert res["storage"] == "local"
    assert res["url"].startswith("/media/")
    assert "public_id" in res

    # Clean up
    deleted = service.delete_file(res["public_id"])
    assert deleted is True


def test_media_upload_requires_authentication(client):
    response = client.post(
        "/api/v1/media/upload",
        files={"file": ("net_session.mp4", io.BytesIO(b"fake-video-file-bytes"), "video/mp4")},
        data={"folder": "net_sessions", "resource_type": "video"},
    )
    assert response.status_code == 401


def test_media_upload_endpoint_authenticated(client, auth_headers):
    file_content = b"fake-video-file-bytes"
    response = client.post(
        "/api/v1/media/upload",
        headers=auth_headers,
        files={"file": ("net_session.mp4", io.BytesIO(file_content), "video/mp4")},
        data={"folder": "net_sessions", "resource_type": "video"},
    )
    assert response.status_code == 201
    data = response.json()
    assert "url" in data
    assert "public_id" in data


def test_media_upload_rejects_invalid_type_and_folder(client, auth_headers):
    bad_type = client.post(
        "/api/v1/media/upload",
        headers=auth_headers,
        files={"file": ("payload.sh", io.BytesIO(b"#!/bin/sh"), "text/x-shellscript")},
        data={"folder": "net_sessions", "resource_type": "raw"},
    )
    assert bad_type.status_code == 400

    bad_folder = client.post(
        "/api/v1/media/upload",
        headers=auth_headers,
        files={"file": ("photo.png", io.BytesIO(b"png-bytes"), "image/png")},
        data={"folder": "../escape", "resource_type": "image"},
    )
    assert bad_folder.status_code == 400


def test_media_upload_enforces_size_limit(client, auth_headers, monkeypatch):
    monkeypatch.setattr(settings, "MEDIA_MAX_UPLOAD_BYTES", 8)
    oversized = client.post(
        "/api/v1/media/upload",
        headers=auth_headers,
        files={"file": ("photo.png", io.BytesIO(b"0123456789"), "image/png")},
        data={"folder": "avatars", "resource_type": "image"},
    )
    assert oversized.status_code == 413
