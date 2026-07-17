"""
TimezoneService: the single business-logic layer for all timezone and
time-related operations. API route handlers stay thin and delegate here.

Controller -> TimezoneService -> TimezoneFinder / ZoneInfo -> Response Model
"""
from __future__ import annotations

import time as time_module
from datetime import datetime
from zoneinfo import available_timezones

from timezonefinder import TimezoneFinder

from app.core.exceptions import InvalidTimezoneError, OceanCoordinatesError
from app.core.logger import get_logger
from app.schemas.response_models import (
    CoordinateResponse,
    CurrentTimeResponse,
    HealthResponse,
    TimezoneListResponse,
    UTCResponse,
)
from app.utils import datetime_utils
from app.utils.offset_utils import offset_from_timedelta

logger = get_logger(__name__)


class TimezoneService:
    """
    Encapsulates all timezone lookup and time computation logic.

    TimezoneFinder loads a sizeable in-memory index, so we build one
    instance and reuse it for the lifetime of the process.
    """

    def __init__(self) -> None:
        logger.info("Initializing TimezoneFinder index...")
        self._finder = TimezoneFinder()
        self._start_time = time_module.monotonic()
        self._all_timezones = sorted(available_timezones())
        logger.info("TimezoneFinder index ready. %d known IANA zones.", len(self._all_timezones))

    # ------------------------------------------------------------------
    # Coordinate lookup
    # ------------------------------------------------------------------
    def resolve_timezone_from_coordinates(self, latitude: float, longitude: float) -> str:
        tz_name = self._finder.timezone_at(lat=latitude, lng=longitude)
        if tz_name is None:
            # timezone_at returns None over open ocean / uncovered areas.
            # Fall back to the closest known timezone within a reasonable radius.
            tz_name = self._finder.closest_timezone_at(lat=latitude, lng=longitude)
        if tz_name is None:
            raise OceanCoordinatesError(
                "No timezone could be determined for these coordinates "
                "(likely open ocean, far from any land mass)."
            )
        return tz_name

    def get_coordinate_response(self, latitude: float, longitude: float) -> CoordinateResponse:
        tz_name = self.resolve_timezone_from_coordinates(latitude, longitude)
        return self.get_coordinate_response_for_timezone(tz_name)

    def get_coordinate_response_for_timezone(self, tz_name: str) -> CoordinateResponse:
        now = datetime_utils.now_in_timezone(tz_name)
        current_offset = datetime_utils.current_utc_offset(now)
        standard_offset = datetime_utils.standard_utc_offset(tz_name, now)
        has_dst = datetime_utils.has_dst(tz_name, now)
        dst_active = datetime_utils.is_dst_active(now)
        dst_interval = datetime_utils.build_dst_interval(tz_name, now) if has_dst else None

        return CoordinateResponse(
            timeZone=tz_name,
            currentLocalTime=now.replace(tzinfo=None),
            currentUtcOffset=offset_from_timedelta(current_offset),
            standardUtcOffset=offset_from_timedelta(standard_offset),
            hasDayLightSaving=has_dst,
            isDayLightSavingActive=dst_active,
            dstInterval=dst_interval,
        )

    # ------------------------------------------------------------------
    # Current time / UTC
    # ------------------------------------------------------------------
    def get_current_time(self, tz_name: str) -> CurrentTimeResponse:
        if tz_name not in self._all_timezones:
            # zoneinfo will also validate, but this gives a clearer error path.
            datetime_utils.get_zoneinfo(tz_name)  # raises InvalidTimezoneError if bad

        now = datetime_utils.now_in_timezone(tz_name)
        return self._build_time_response(now, tz_name, CurrentTimeResponse)

    def get_utc_time(self) -> UTCResponse:
        now = datetime_utils.utc_now()
        return self._build_time_response(now, "UTC", UTCResponse)

    @staticmethod
    def _build_time_response(now: datetime, tz_name: str, model_cls):
        dst_active = datetime_utils.is_dst_active(now)
        return model_cls(
            year=now.year,
            month=now.month,
            day=now.day,
            hour=now.hour,
            minute=now.minute,
            seconds=now.second,
            milliSeconds=now.microsecond // 1000,
            dateTime=now.replace(tzinfo=None),
            date=now.strftime("%Y-%m-%d"),
            time=now.strftime("%H:%M:%S"),
            timeZone=tz_name,
            dayOfWeek=now.strftime("%A"),
            dstActive=dst_active,
        )

    # ------------------------------------------------------------------
    # Timezone list
    # ------------------------------------------------------------------
    def list_timezones(self) -> TimezoneListResponse:
        return TimezoneListResponse(timeZones=self._all_timezones, count=len(self._all_timezones))

    def is_valid_timezone(self, tz_name: str) -> bool:
        return tz_name in self._all_timezones

    # ------------------------------------------------------------------
    # Health
    # ------------------------------------------------------------------
    def get_health(self, version: str) -> HealthResponse:
        uptime = time_module.monotonic() - self._start_time
        return HealthResponse(status="healthy", version=version, uptimeSeconds=round(uptime, 3))


# Singleton instance shared across the app. TimezoneFinder's index is
# expensive to build, so we only want one per process.
timezone_service = TimezoneService()
