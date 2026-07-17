from __future__ import annotations

from fastapi import APIRouter, Query

from app.core.exceptions import InvalidTimezoneError
from app.schemas.response_models import CoordinateResponse, TimezoneListResponse
from app.services.timezone_service import timezone_service

router = APIRouter()


@router.get(
    "/coordinate",
    response_model=CoordinateResponse,
    summary="Resolve timezone and time info from latitude/longitude",
)
def get_timezone_by_coordinate(
    latitude: float = Query(..., ge=-90.0, le=90.0, description="Latitude, -90 to 90."),
    longitude: float = Query(..., ge=-180.0, le=180.0, description="Longitude, -180 to 180."),
) -> CoordinateResponse:
    return timezone_service.get_coordinate_response(latitude, longitude)


@router.get(
    "/list",
    response_model=TimezoneListResponse,
    summary="List all supported IANA timezone identifiers",
)
def list_timezones() -> TimezoneListResponse:
    return timezone_service.list_timezones()


@router.get(
    "/zone",
    response_model=CoordinateResponse,
    summary="Get full timezone info (offsets, DST) for a named IANA timezone",
)
def get_timezone_info(
    timezone: str = Query(..., description="IANA timezone identifier, e.g. 'Europe/London'."),
) -> CoordinateResponse:
    if not timezone_service.is_valid_timezone(timezone):
        raise InvalidTimezoneError(f"Unknown IANA timezone: '{timezone}'.")
    return timezone_service.get_coordinate_response_for_timezone(timezone)
