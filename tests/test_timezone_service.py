"""
Unit tests for the TimezoneService business logic layer, independent of
the HTTP layer.
"""
from __future__ import annotations

import pytest

from app.core.exceptions import InvalidTimezoneError
from app.services.timezone_service import timezone_service


def test_resolve_timezone_from_coordinates_land():
    tz = timezone_service.resolve_timezone_from_coordinates(30.709357, 76.695096)
    assert tz == "Asia/Kolkata"


def test_resolve_timezone_from_coordinates_returns_string_for_ocean():
    # timezonefinder's closest_timezone_at fallback should resolve most
    # ocean points to an Etc/GMT offset zone rather than raising.
    tz = timezone_service.resolve_timezone_from_coordinates(0.0, -30.0)
    assert isinstance(tz, str)
    assert len(tz) > 0


def test_get_current_time_invalid_timezone_raises():
    with pytest.raises(InvalidTimezoneError):
        timezone_service.get_current_time("Totally/Invalid")


def test_list_timezones_contains_known_zones():
    result = timezone_service.list_timezones()
    assert "Asia/Kolkata" in result.timeZones
    assert result.count == len(result.timeZones)


def test_is_valid_timezone():
    assert timezone_service.is_valid_timezone("Asia/Kolkata") is True
    assert timezone_service.is_valid_timezone("Not/Real") is False


def test_dst_region_has_interval():
    resp = timezone_service.get_coordinate_response_for_timezone("America/New_York")
    assert resp.hasDayLightSaving is True
    assert resp.dstInterval is not None
    assert resp.dstInterval.dstStart < resp.dstInterval.dstEnd


def test_non_dst_region_has_no_interval():
    resp = timezone_service.get_coordinate_response_for_timezone("Asia/Kolkata")
    assert resp.hasDayLightSaving is False
    assert resp.dstInterval is None
