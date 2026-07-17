from __future__ import annotations

from fastapi import APIRouter, Query

from app.schemas.response_models import CurrentTimeResponse, UTCResponse
from app.services.timezone_service import timezone_service

router = APIRouter()


@router.get(
    "/current",
    response_model=CurrentTimeResponse,
    summary="Get the current local time for a given IANA timezone",
)
def get_current_time(
    timezone: str = Query(
        ...,
        description="IANA timezone identifier, e.g. 'Asia/Kolkata' or 'America/New_York'.",
        examples=["Asia/Kolkata"],
    ),
) -> CurrentTimeResponse:
    return timezone_service.get_current_time(timezone)


@router.get(
    "/utc",
    response_model=UTCResponse,
    summary="Get the current UTC time",
)
def get_utc_time() -> UTCResponse:
    return timezone_service.get_utc_time()
