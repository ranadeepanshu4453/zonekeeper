"""
Custom exception types and their FastAPI exception handlers.

All API errors are returned in a consistent envelope:

{
    "success": false,
    "error": {
        "code": "INVALID_COORDINATES",
        "message": "Latitude must be between -90 and 90."
    }
}
"""
from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class TimeAPIException(Exception):
    """Base exception for all domain-level errors raised by this API."""

    status_code: int = status.HTTP_400_BAD_REQUEST
    code: str = "BAD_REQUEST"

    def __init__(self, message: str, code: str | None = None, status_code: int | None = None):
        self.message = message
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code
        super().__init__(message)


class InvalidCoordinatesError(TimeAPIException):
    status_code = status.HTTP_400_BAD_REQUEST
    code = "INVALID_COORDINATES"


class TimezoneNotFoundError(TimeAPIException):
    status_code = status.HTTP_404_NOT_FOUND
    code = "TIMEZONE_NOT_FOUND"


class InvalidTimezoneError(TimeAPIException):
    status_code = status.HTTP_400_BAD_REQUEST
    code = "INVALID_TIMEZONE"


class OceanCoordinatesError(TimeAPIException):
    status_code = status.HTTP_404_NOT_FOUND
    code = "OCEAN_COORDINATES"


def _error_envelope(code: str, message: str) -> dict:
    return {"success": False, "error": {"code": code, "message": message}}


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(TimeAPIException)
    async def handle_time_api_exception(request: Request, exc: TimeAPIException):
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_envelope(exc.code, exc.message),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError):
        first_error = exc.errors()[0] if exc.errors() else {}
        loc = ".".join(str(x) for x in first_error.get("loc", []) if x != "query")
        msg = first_error.get("msg", "Invalid request parameters.")
        message = f"{loc}: {msg}" if loc else msg
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=_error_envelope("VALIDATION_ERROR", message),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception):
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_error_envelope("INTERNAL_SERVER_ERROR", "An unexpected error occurred."),
        )
