import os
from typing import List, Optional, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

INSECURE_SECRET_KEYS = {
    "orvyn-super-secret-jwt-key-change-this-in-production-12345",
    "your-jwt-secret-key",
    "changeme",
    "secret",
}


class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    SEED_DEMO_DATA: Optional[bool] = None
    PROJECT_NAME: str = "ORVYN Cricket Intelligence Backend"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # JWT & Auth
    SECRET_KEY: str = "orvyn-super-secret-jwt-key-change-this-in-production-12345"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Database
    DATABASE_URL: str = "postgresql://orvyn:orvyn_dev@localhost:5432/orvyn"
    
    # Cloudinary
    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""
    CLOUDINARY_URL: str = ""
    
    # Local Storage Fallback & Upload Limits
    UPLOAD_DIR: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "uploads")
    MEDIA_MAX_UPLOAD_BYTES: int = 15 * 1024 * 1024
    PERFORMANCE_VIDEO_DIR: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "private_videos")
    PERFORMANCE_MODEL_PATH: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "models", "pose_landmarker_full.task")
    PERFORMANCE_MAX_VIDEO_BYTES: int = 100 * 1024 * 1024
    PERFORMANCE_MAX_VIDEO_SECONDS: int = 180
    PERFORMANCE_SAMPLE_INTERVAL_SECONDS: float = 0.5
    PERFORMANCE_MAX_SAMPLED_FRAMES: int = 240
    PERFORMANCE_MIN_LANDMARK_VISIBILITY: float = 0.5
    
    # Rate limiting
    RATE_LIMIT_ENABLED: bool = True
    AUTH_RATE_LIMIT_MAX_REQUESTS: int = 30
    AUTH_RATE_LIMIT_WINDOW_SECONDS: int = 60
    MEDIA_RATE_LIMIT_MAX_REQUESTS: int = 30
    MEDIA_RATE_LIMIT_WINDOW_SECONDS: int = 60

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, list):
            return v
        return ["http://localhost:3000", "http://127.0.0.1:3000"]

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.strip().lower() == "production"

    def should_seed_demo_data(self) -> bool:
        if self.SEED_DEMO_DATA is not None:
            return self.SEED_DEMO_DATA
        return not self.is_production

    def validate_production_settings(self) -> None:
        """Fail fast on unsafe configuration when running in production."""
        if not self.is_production:
            return
        if self.SECRET_KEY in INSECURE_SECRET_KEYS or len(self.SECRET_KEY.strip()) < 32:
            raise RuntimeError("Unsafe SECRET_KEY configured for production. Set a strong SECRET_KEY (>= 32 chars).")
        if not self.CORS_ORIGINS or "*" in self.CORS_ORIGINS:
            raise RuntimeError("CORS_ORIGINS cannot contain '*' or be empty in production.")
        if self.DATABASE_URL.strip().lower().startswith("sqlite"):
            raise RuntimeError("SQLite DATABASE_URL is not supported in production. Configure PostgreSQL.")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
