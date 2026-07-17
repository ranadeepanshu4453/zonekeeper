"""
Test suite covering:
- Valid coordinates
- Ocean coordinates
- Invalid latitude / longitude
- Antarctica
- DST regions
- Non-DST regions
- /Time/current, /Time/utc, /TimeZone/list, /health
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# ----------------------------------------------------------------------
# /health
# ----------------------------------------------------------------------
def test_health_check():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert data["uptimeSeconds"] >= 0


# ----------------------------------------------------------------------
# /api/TimeZone/coordinate
# ----------------------------------------------------------------------
def test_coordinate_valid_india_no_dst():
    resp = client.get("/api/TimeZone/coordinate", params={"latitude": 30.709357, "longitude": 76.695096})
    assert resp.status_code == 200
    data = resp.json()
    assert data["timeZone"] == "Asia/Kolkata"
    assert data["hasDayLightSaving"] is False
    assert data["isDayLightSavingActive"] is False
    assert data["dstInterval"] is None
    assert data["currentUtcOffset"]["seconds"] == 19800  # +05:30


def test_coordinate_valid_dst_region_new_york():
    resp = client.get("/api/TimeZone/coordinate", params={"latitude": 40.7128, "longitude": -74.0060})
    assert resp.status_code == 200
    data = resp.json()
    assert data["timeZone"] == "America/New_York"
    assert data["hasDayLightSaving"] is True
    assert data["dstInterval"] is not None
    assert "dstStart" in data["dstInterval"]
    assert "dstEnd" in data["dstInterval"]


def test_coordinate_non_dst_region_japan():
    resp = client.get("/api/TimeZone/coordinate", params={"latitude": 35.6762, "longitude": 139.6503})
    assert resp.status_code == 200
    data = resp.json()
    assert data["timeZone"] == "Asia/Tokyo"
    assert data["hasDayLightSaving"] is False
    assert data["dstInterval"] is None


def test_coordinate_antarctica():
    # McMurdo Station area
    resp = client.get("/api/TimeZone/coordinate", params={"latitude": -77.85, "longitude": 166.6666})
    assert resp.status_code == 200
    data = resp.json()
    assert "timeZone" in data
    assert data["timeZone"].startswith("Antarctica") or data["timeZone"] == "Pacific/Auckland"


def test_coordinate_ocean_falls_back_or_404():
    # Middle of the Atlantic ocean, far from land
    resp = client.get("/api/TimeZone/coordinate", params={"latitude": 0.0, "longitude": -30.0})
    # timezonefinder resolves this to an Etc/GMT offset zone, which is valid,
    # but assert it either succeeds with an Etc/GMT zone or cleanly 404s.
    assert resp.status_code in (200, 404)
    if resp.status_code == 200:
        data = resp.json()
        assert data["timeZone"].startswith("Etc/") or "/" in data["timeZone"]


def test_coordinate_invalid_latitude_too_high():
    resp = client.get("/api/TimeZone/coordinate", params={"latitude": 999, "longitude": 0})
    assert resp.status_code == 422
    data = resp.json()
    assert data["success"] is False
    assert "error" in data


def test_coordinate_invalid_latitude_too_low():
    resp = client.get("/api/TimeZone/coordinate", params={"latitude": -999, "longitude": 0})
    assert resp.status_code == 422


def test_coordinate_invalid_longitude():
    resp = client.get("/api/TimeZone/coordinate", params={"latitude": 0, "longitude": 999})
    assert resp.status_code == 422


def test_coordinate_missing_params():
    resp = client.get("/api/TimeZone/coordinate")
    assert resp.status_code == 422


# ----------------------------------------------------------------------
# /api/TimeZone/list
# ----------------------------------------------------------------------
def test_timezone_list():
    resp = client.get("/api/TimeZone/list")
    assert resp.status_code == 200
    data = resp.json()
    assert data["count"] > 300
    assert "Asia/Kolkata" in data["timeZones"]
    assert "America/New_York" in data["timeZones"]
    assert "UTC" in data["timeZones"] or "Etc/UTC" in data["timeZones"]


# ----------------------------------------------------------------------
# /api/TimeZone/zone
# ----------------------------------------------------------------------
def test_timezone_zone_valid():
    resp = client.get("/api/TimeZone/zone", params={"timezone": "Europe/London"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["timeZone"] == "Europe/London"


def test_timezone_zone_invalid():
    resp = client.get("/api/TimeZone/zone", params={"timezone": "Not/AZone"})
    assert resp.status_code == 400
    data = resp.json()
    assert data["error"]["code"] == "INVALID_TIMEZONE"


# ----------------------------------------------------------------------
# /api/Time/current
# ----------------------------------------------------------------------
def test_current_time_valid():
    resp = client.get("/api/Time/current", params={"timezone": "Asia/Kolkata"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["timeZone"] == "Asia/Kolkata"
    assert data["dayOfWeek"] in {
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
    }
    assert 0 <= data["hour"] <= 23


def test_current_time_invalid_timezone():
    resp = client.get("/api/Time/current", params={"timezone": "Mars/OlympusMons"})
    assert resp.status_code == 400
    data = resp.json()
    assert data["success"] is False
    assert data["error"]["code"] == "INVALID_TIMEZONE"


def test_current_time_missing_param():
    resp = client.get("/api/Time/current")
    assert resp.status_code == 422


# ----------------------------------------------------------------------
# /api/Time/utc
# ----------------------------------------------------------------------
def test_utc_time():
    resp = client.get("/api/Time/utc")
    assert resp.status_code == 200
    data = resp.json()
    assert data["timeZone"] == "UTC"
    assert data["dstActive"] is False


# ----------------------------------------------------------------------
# Root
# ----------------------------------------------------------------------
def test_root():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "name" in resp.json()
