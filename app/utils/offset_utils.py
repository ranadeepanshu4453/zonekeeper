"""
Helpers for converting a UTC offset (timedelta) into the multi-unit
representation used throughout the TimeAPI.io-compatible response models.
"""
from __future__ import annotations

from datetime import timedelta

from app.schemas.response_models import OffsetModel


def offset_from_timedelta(delta: timedelta | None) -> OffsetModel:
    """Build an OffsetModel from a timedelta, defaulting to zero offset."""
    if delta is None:
        delta = timedelta(0)

    total_seconds = int(delta.total_seconds())
    return OffsetModel(
        seconds=total_seconds,
        milliseconds=total_seconds * 1000,
        ticks=total_seconds * 10_000_000,  # .NET-style ticks (100ns units)
        nanoseconds=total_seconds * 1_000_000_000,
    )


def format_offset_string(delta: timedelta | None) -> str:
    """Format a timedelta as a '+HH:MM' / '-HH:MM' style UTC offset string."""
    if delta is None:
        delta = timedelta(0)

    total_minutes = int(delta.total_seconds() // 60)
    sign = "+" if total_minutes >= 0 else "-"
    total_minutes = abs(total_minutes)
    hours, minutes = divmod(total_minutes, 60)
    return f"{sign}{hours:02d}:{minutes:02d}"
