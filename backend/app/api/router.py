from fastapi import APIRouter

from app.api.routes import health, maps


api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(maps.router, prefix="/maps", tags=["maps"])
