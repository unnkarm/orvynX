import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import SessionLocal
from app.db.init_db import init_db
from app.models.user import User


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: ensure upload directory exists and database is initialized with initial seed
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(settings.PERFORMANCE_VIDEO_DIR, exist_ok=True)
    try:
        db = SessionLocal()
        try:
            if not db.query(User).first():
                init_db(db)
        finally:
            db.close()
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f"Database check during startup: {e}")
    yield
    # Shutdown logic (if any)


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        "ORVYN Backend API: High-performance FastAPI backend for the Cricket Intelligence Network. "
        "Integrates PostgreSQL + SQLAlchemy, JWT Authentication, Alembic Migrations, "
        "OpenCV + MediaPipe Computer Vision, Scikit-Learn ML, and Cloudinary Media Storage."
    ),
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount local uploads directory if it exists for media fallback
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.PERFORMANCE_VIDEO_DIR, exist_ok=True)
app.mount("/media", StaticFiles(directory=settings.UPLOAD_DIR), name="media")

# Mount API v1 router
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint to verify backend service readiness."""
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
    }


@app.get("/", tags=["Root"])
def root():
    """Root welcoming endpoint with links to documentation."""
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "docs": "/docs",
        "api_v1": settings.API_V1_STR,
    }
