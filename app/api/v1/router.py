"""
Aggregates all v1 endpoint routers.

Path layout mirrors TimeAPI.io:
  /api/TimeZone/coordinate
  /api/TimeZone/list
  /api/TimeZone/zone
  /api/Time/current
  /api/Time/utc
  /health   (mounted separately, at the app root, in main.py)
"""
from fastapi import APIRouter

from app.api.v1.endpoints import time as time_endpoints
from app.api.v1.endpoints import timezone as timezone_endpoints

api_router = APIRouter()

api_router.include_router(timezone_endpoints.router, prefix="/TimeZone", tags=["TimeZone"])
api_router.include_router(time_endpoints.router, prefix="/Time", tags=["Time"])
