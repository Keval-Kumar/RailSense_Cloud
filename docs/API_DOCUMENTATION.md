# API Documentation

Interactive Swagger/OpenAPI docs are served at `/docs` and `/openapi.json`.

## Endpoints (`/api/v1`)
- `GET /stations/search?q=<query>&limit=12` — Station autocomplete by code, name, city, or alias.
- `GET /trains/between-stations?origin=...&destination=...&journey_date=YYYY-MM-DD&passengers=3` — Direct trains with availability, crowd, delay, and boarding alternatives.
- `GET /trains/{train_number}` — Full train metadata, stops, classes, and coach composition.
- `GET /trains/{train_number}/schedule` — Scheduled stops and halts.
- `GET /trains/{train_number}/classes` — Classes and coach composition.
- `GET /availability?train_number=...&from_code=...&to_code=...&journey_date=...&passengers=3` — Multi-passenger availability breakdown.
- `GET /fare?train_number=...&from_code=...&to_code=...&class_code=...&passengers=3` — Estimated fare breakdown.
- `GET /tatkal?train_number=...&journey_date=...&boarding_code=...` — Configurable Tatkal booking open date/time from originating station departure.
- `GET /running-status?train_number=...&journey_date=...` — Live running status (returns `UNAVAILABLE` in Local Demo Mode).
- `POST /predictions/crowd` — ML general coach crowd prediction.
- `POST /predictions/delay` — Historical delay risk & punctuality prediction.
- `POST /predictions/waitlist` — ML waitlist confirmation probability (or insufficient data notice).
- `POST /recommendations` — Full journey recommendation engine (`BEST_OVERALL`, `BEST_SEAT_CHANCE`, `BEST_BUDGET`, `FASTEST`, `LEAST_CROWDED`, `MOST_RELIABLE`).
- `GET /analytics/overview?train_number=...&journey_date=...` — Combined analytics payload for dashboard charts.
- `GET /cloud/health` — Service health, DB, cache, MinIO, telemetry, and background jobs.
- `POST /crowd-reports` & `GET /crowd-reports` — Submit/list moderated passenger crowd reports.
- `GET /data-sources/status` — Active data provider status.
- `GET /metrics` — Prometheus exposition format metrics.
