from __future__ import annotations

from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.response_models import HealthResponse
from app.services.timezone_service import timezone_service

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check endpoint",
    tags=["Health"],
)
def health_check() -> HealthResponse:
    settings = get_settings()
    return timezone_service.get_health(settings.app_version)
