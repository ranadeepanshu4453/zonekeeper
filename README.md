# Self-Hosted Time API

A self-hosted, dependency-free Time API compatible with the [TimeAPI.io](https://timeapi.io)
response format — no external API calls, no database, no rate limits but your own.

Built with **FastAPI**, **timezonefinder**, and Python's built-in **zoneinfo**.

## Phase 1 (this release)

| Endpoint | Description |
|---|---|
| `GET /api/TimeZone/coordinate` | Resolve IANA timezone + offsets/DST from lat/lng |
| `GET /api/TimeZone/list` | List all supported IANA timezone identifiers |
| `GET /api/TimeZone/zone` | Timezone info by name (bonus, same shape as `/coordinate`) |
| `GET /api/Time/current` | Current local time for a given timezone |
| `GET /api/Time/utc` | Current UTC time |
| `GET /health` | Health check (for load balancers / k8s probes) |

Interactive API docs are auto-generated at `/docs` (Swagger UI) and `/redoc`.

## Quick Start (Windows)

Double-click `run.bat`, or from Command Prompt / PowerShell:

```bat
run.bat
```

This creates a `.venv` virtual environment (first run only), installs
dependencies, and starts the server at http://127.0.0.1:8000/docs.

Press `CTRL+C` to stop. Run `run.bat` again any time — it won't recreate the
virtual environment if it already exists.

### Manual setup (Windows)

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### macOS / Linux

```bash
./run.sh
```

or manually:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Example Requests

```bash
# Resolve timezone from coordinates
curl "http://localhost:8000/api/TimeZone/coordinate?latitude=30.709357&longitude=76.695096"

# Current time in a specific zone
curl "http://localhost:8000/api/Time/current?timezone=Asia/Kolkata"

# Current UTC time
curl "http://localhost:8000/api/Time/utc"

# All supported timezones
curl "http://localhost:8000/api/TimeZone/list"

# Health check
curl "http://localhost:8000/health"
```

### Example response — `/api/TimeZone/coordinate`

```json
{
    "timeZone": "Asia/Kolkata",
    "currentLocalTime": "2026-07-17T14:05:32.123456",
    "currentUtcOffset": {
        "seconds": 19800,
        "milliseconds": 19800000,
        "ticks": 198000000000,
        "nanoseconds": 19800000000000
    },
    "standardUtcOffset": {
        "seconds": 19800,
        "milliseconds": 19800000,
        "ticks": 198000000000,
        "nanoseconds": 19800000000000
    },
    "hasDayLightSaving": false,
    "isDayLightSavingActive": false,
    "dstInterval": null
}
```

For a zone that does observe DST (e.g. `America/New_York`), `hasDayLightSaving` is
`true` and `dstInterval` contains the UTC instants of this year's DST start/end.

## Error Format

All errors — validation failures, unknown timezones, ocean coordinates with no
resolvable zone — return a consistent envelope instead of a raw framework error:

```json
{
    "success": false,
    "error": {
        "code": "INVALID_COORDINATES",
        "message": "Latitude must be between -90 and 90."
    }
}
```

| Code | HTTP Status | Meaning |
|---|---|---|
| `VALIDATION_ERROR` | 422 | Query parameter failed validation |
| `INVALID_TIMEZONE` | 400 | Timezone name is not a known IANA identifier |
| `OCEAN_COORDINATES` | 404 | No timezone resolvable for the given coordinates |
| `TIMEZONE_NOT_FOUND` | 404 | (reserved for future use) |
| `INTERNAL_SERVER_ERROR` | 500 | Unexpected server error |

## Project Structure

```
time-api/
├── app/
│   ├── api/v1/
│   │   ├── endpoints/
│   │   │   ├── time.py        # /api/Time/*
│   │   │   ├── timezone.py    # /api/TimeZone/*
│   │   │   └── health.py      # /health
│   │   └── router.py          # aggregates endpoint routers
│   ├── core/
│   │   ├── config.py          # pydantic-settings, env-driven
│   │   ├── exceptions.py      # typed exceptions + handlers
│   │   └── logger.py
│   ├── services/
│   │   └── timezone_service.py   # ALL business logic lives here
│   ├── schemas/
│   │   ├── request_models.py
│   │   └── response_models.py
│   ├── utils/
│   │   ├── datetime_utils.py  # DST interval detection, offsets
│   │   └── offset_utils.py
│   └── main.py
├── tests/
│   ├── test_endpoints.py      # HTTP-level tests
│   └── test_timezone_service.py  # service-level unit tests
├── run.bat                    # Windows quick start
├── run.sh                     # macOS/Linux quick start
├── requirements.txt
└── README.md
```

Request flow is always:

```
Route (thin controller)
    → TimezoneService (business logic)
        → TimezoneFinder / zoneinfo
            → Pydantic response model
```

This keeps route handlers trivial and puts all logic somewhere unit-testable
without spinning up HTTP.

## How DST Interval Is Computed

Python's `zoneinfo` module ships with the IANA tz database and resolves the
correct offset for any instant, but it doesn't expose "when does DST start/end
this year" directly. This service determines it by:

1. Checking if standard (Jan) and mid-year (Jul) offsets differ → zone has DST.
2. Scanning day-by-day through the year for a change in UTC offset.
3. Bisecting the day where a change is found down to minute precision.
4. Determining direction (into/out of DST) by comparing the offset just after
   the transition to the zone's standard offset.

Results are effectively O(365) scans with a ~6-step bisection each — cheap
enough to compute per-request without caching, though a Redis-based cache is
a natural Phase 4 addition if you're serving DST intervals at very high
volume.

## Testing

```bash
pip install -r requirements-dev.txt
pytest -v
```

Coverage includes: valid coordinates, ocean coordinates, invalid lat/lng,
Antarctica, DST and non-DST regions, invalid timezones, and every endpoint's
happy path.

## Configuration

All configuration is optional and environment-variable driven (prefix
`TIMEAPI_`). See `.env.example`. Defaults work out of the box with zero
configuration.

## Roadmap

- **Phase 2** — time conversion, UTC-offset endpoint, DST interval as its own
  endpoint, `/api/TimeZone/validate`
- **Phase 3** — sunrise/sunset, moon phase, holiday calendar, ISO week,
  Unix timestamp utilities
- **Phase 4** — Redis caching, rate limiting, Prometheus metrics, containerization
- **Phase 5** — multi-region deployment, API keys, client SDKs

## License

Use freely in your own infrastructure.
