"""
Datetime / timezone math helpers.

This module contains the logic for:
- Resolving the current local time in a given IANA timezone
- Determining whether a timezone observes DST at all
- Determining whether DST is currently active
- Computing the DST transition interval (start/end) for the current year
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone as dt_timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.core.exceptions import InvalidTimezoneError
from app.schemas.response_models import DSTInterval


def get_zoneinfo(tz_name: str) -> ZoneInfo:
    try:
        return ZoneInfo(tz_name)
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        raise InvalidTimezoneError(f"Unknown IANA timezone: '{tz_name}'.")


def now_in_timezone(tz_name: str) -> datetime:
    tz = get_zoneinfo(tz_name)
    return datetime.now(tz)


def utc_now() -> datetime:
    return datetime.now(dt_timezone.utc)


def current_utc_offset(dt: datetime) -> timedelta:
    offset = dt.utcoffset()
    return offset if offset is not None else timedelta(0)


def standard_utc_offset(tz_name: str, dt: datetime) -> timedelta:
    """
    The non-DST ("standard") offset for the timezone, computed by inspecting
    a date in January and a date in July of the same year and taking
    whichever has the smaller (more negative / less advanced) offset.
    This is a reliable heuristic across both hemispheres.
    """
    tz = get_zoneinfo(tz_name)
    year = dt.year
    jan = datetime(year, 1, 15, 12, 0, 0, tzinfo=tz)
    jul = datetime(year, 7, 15, 12, 0, 0, tzinfo=tz)
    jan_offset = jan.utcoffset() or timedelta(0)
    jul_offset = jul.utcoffset() or timedelta(0)
    return min(jan_offset, jul_offset)


def has_dst(tz_name: str, dt: datetime) -> bool:
    """A timezone 'has DST' if its standard and observed offsets differ
    at any point during the year."""
    tz = get_zoneinfo(tz_name)
    year = dt.year
    jan = datetime(year, 1, 15, 12, 0, 0, tzinfo=tz)
    jul = datetime(year, 7, 15, 12, 0, 0, tzinfo=tz)
    jan_offset = jan.utcoffset() or timedelta(0)
    jul_offset = jul.utcoffset() or timedelta(0)
    return jan_offset != jul_offset


def is_dst_active(dt: datetime) -> bool:
    dst = dt.dst()
    return bool(dst) and dst != timedelta(0)


def find_dst_transitions(tz_name: str, year: int) -> tuple[datetime | None, datetime | None]:
    """
    Find the two DST transition instants (in UTC) for a given year by
    scanning day-by-day for a change in UTC offset. Returns
    (dst_start_utc, dst_end_utc) sorted chronologically as
    (transition_into_dst, transition_out_of_dst). Either may be None if
    the zone does not observe DST.

    This is a pragmatic O(365) scan using zoneinfo's own resolved offsets,
    refined to minute precision with a bisection pass. It is not
    performance critical since results can be cached per (tz, year).
    """
    tz = get_zoneinfo(tz_name)

    if not has_dst(tz_name, datetime(year, 6, 1, tzinfo=tz)):
        return None, None

    transitions: list[datetime] = []
    prev = datetime(year, 1, 1, 0, 0, 0, tzinfo=tz)
    prev_offset = prev.utcoffset()

    current = prev
    one_day = timedelta(days=1)
    end_of_year = datetime(year, 12, 31, 23, 59, 59, tzinfo=tz)

    while current < end_of_year:
        nxt = current + one_day
        nxt_offset = nxt.utcoffset()
        if nxt_offset != prev_offset:
            # Bisect within [current, nxt] to find the transition to the minute
            lo, hi = current, nxt
            lo_offset = prev_offset
            while (hi - lo) > timedelta(minutes=1):
                mid = lo + (hi - lo) / 2
                mid_offset = mid.utcoffset()
                if mid_offset == lo_offset:
                    lo = mid
                else:
                    hi = mid
            hi_utc = hi.astimezone(dt_timezone.utc)
            # Snap to the nearest minute boundary; real-world DST transitions
            # occur on clean minute boundaries and bisection leaves sub-minute noise.
            hi_utc = hi_utc.replace(second=0, microsecond=0) + (
                timedelta(minutes=1) if hi_utc.second >= 30 else timedelta(0)
            )
            transitions.append(hi_utc)
            prev_offset = nxt_offset
        current = nxt

    if len(transitions) < 2:
        return None, None

    # First two transitions of the year define the DST interval.
    first, second = transitions[0], transitions[1]

    # Determine which transition moves INTO dst (offset increases)
    std_offset = standard_utc_offset(tz_name, datetime(year, 6, 1, tzinfo=tz))

    offset_just_after_first = (first + timedelta(minutes=2)).astimezone(tz).utcoffset()
    if offset_just_after_first is not None and offset_just_after_first > std_offset:
        return first, second
    return second, first


def build_dst_interval(tz_name: str, dt: datetime) -> DSTInterval | None:
    if not has_dst(tz_name, dt):
        return None

    dst_start, dst_end = find_dst_transitions(tz_name, dt.year)
    if dst_start is None or dst_end is None:
        return None

    return DSTInterval(
        dstStart=dst_start,
        dstEnd=dst_end,
    )
