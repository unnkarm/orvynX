from fastapi import APIRouter
from app.api.v1.endpoints import (
    athletes,
    auth,
    athlete_logs,
    community,
    media,
    opportunities,
    organizations,
    scouts,
    studio,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(athletes.router, prefix="/athletes", tags=["Athletes"])
api_router.include_router(athlete_logs.router, prefix="/athlete-logs", tags=["Athlete activity"])
api_router.include_router(scouts.router, prefix="/scouts", tags=["Scouts & Coaches"])
api_router.include_router(organizations.router, prefix="/organizations", tags=["Organizations"])
api_router.include_router(opportunities.router, prefix="/opportunities", tags=["Opportunities"])
api_router.include_router(community.router, prefix="/community", tags=["Community"])
api_router.include_router(studio.router, prefix="/studio", tags=["Performance Studio (AI / Vision / ML)"])
api_router.include_router(media.router, prefix="/media", tags=["Media Storage (Cloudinary)"])
