"""
Typed response models. These give us automatic validation, serialization,
and OpenAPI documentation, and keep the response shape compatible with
TimeAPI.io consumers.
"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class OffsetModel(BaseModel):
    seconds: int = Field(..., description="UTC offset in whole seconds.")
    milliseconds: int = Field(..., description="UTC offset in whole milliseconds.")
    ticks: int = Field(..., description="UTC offset in .NET-style ticks (100ns units).")
    nanoseconds: int = Field(..., description="UTC offset in nanoseconds.")


class DSTInterval(BaseModel):
    dstStart: datetime = Field(..., description="UTC instant DST begins for this year.")
    dstEnd: datetime = Field(..., description="UTC instant DST ends for this year.")


class CoordinateResponse(BaseModel):
    timeZone: str
    currentLocalTime: datetime
    currentUtcOffset: OffsetModel
    standardUtcOffset: OffsetModel
    hasDayLightSaving: bool
    isDayLightSavingActive: bool
    dstInterval: DSTInterval | None = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "timeZone": "Asia/Kolkata",
                "currentLocalTime": "2026-07-17T14:05:32.123456",
                "currentUtcOffset": {
                    "seconds": 19800,
                    "milliseconds": 19800000,
                    "ticks": 198000000000,
                    "nanoseconds": 19800000000000,
                },
                "standardUtcOffset": {
                    "seconds": 19800,
                    "milliseconds": 19800000,
                    "ticks": 198000000000,
                    "nanoseconds": 19800000000000,
                },
                "hasDayLightSaving": False,
                "isDayLightSavingActive": False,
                "dstInterval": None,
            }
        }
    }


class CurrentTimeResponse(BaseModel):
    year: int
    month: int
    day: int
    hour: int
    minute: int
    seconds: int
    milliSeconds: int
    dateTime: datetime
    date: str
    time: str
    timeZone: str
    dayOfWeek: str
    dstActive: bool


class UTCResponse(BaseModel):
    year: int
    month: int
    day: int
    hour: int
    minute: int
    seconds: int
    milliSeconds: int
    dateTime: datetime
    date: str
    time: str
    timeZone: str = "UTC"
    dayOfWeek: str
    dstActive: bool = False


class TimezoneListResponse(BaseModel):
    timeZones: list[str]
    count: int


class HealthResponse(BaseModel):
    status: str
    version: str
    uptimeSeconds: float


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail
