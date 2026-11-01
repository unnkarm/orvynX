import io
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


def test_media_upload_endpoint(client):
    file_content = b"fake-video-file-bytes"
    response = client.post(
        "/api/v1/media/upload",
        files={"file": ("net_session.mp4", io.BytesIO(file_content), "video/mp4")},
        data={"folder": "net_sessions", "resource_type": "video"},
    )
    assert response.status_code == 201
    data = response.json()
    assert "url" in data
    assert "public_id" in data
