"""
Request/query parameter models with validation.
"""
from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class CoordinateQuery(BaseModel):
    latitude: float = Field(..., description="Latitude in decimal degrees, -90 to 90.")
    longitude: float = Field(..., description="Longitude in decimal degrees, -180 to 180.")

    @field_validator("latitude")
    @classmethod
    def validate_latitude(cls, v: float) -> float:
        if not (-90.0 <= v <= 90.0):
            raise ValueError("Latitude must be between -90 and 90.")
        return v

    @field_validator("longitude")
    @classmethod
    def validate_longitude(cls, v: float) -> float:
        if not (-180.0 <= v <= 180.0):
            raise ValueError("Longitude must be between -180 and 180.")
        return v


class TimezoneQuery(BaseModel):
    timezone: str = Field(..., description="IANA timezone identifier, e.g. 'Asia/Kolkata'.")
