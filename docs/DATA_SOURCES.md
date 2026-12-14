# Data Sources & Freshness Strategy

RailSense Cloud uses a **modular provider adapter architecture** (`backend/app/providers/interfaces.py`) so that data sources are decoupled from business logic:

- `TrainScheduleProvider`
- `TrainBetweenStationsProvider`
- `SeatAvailabilityProvider`
- `FareProvider`
- `TrainRunningStatusProvider`
- `HistoricalDelayProvider`
- `TatkalAvailabilityProvider`

## Data Modes
1. **LOCAL_DEMO (Active Default)**: Uses curated Indian Railways demonstration data (`backend/app/data/seed_data.py`) covering 23 stations and 12 trains across Bengaluru–Chennai, Bengaluru–Coimbatore, Mysuru–Mangaluru, and Mysuru–Coimbatore corridors.
2. **PUBLIC_DATA**: Supports loading legally accessible public timetable/station CSVs into PostgreSQL/MinIO.
3. **AUTHORIZED_LIVE**: Adapter-ready for future integration with an authorized railway API using backend-only environment variables (`RAILWAY_API_BASE_URL`, `RAILWAY_API_KEY`).

## Freshness Labels
Every API response includes a `freshness` object with `source_type` and `data_status`:
- `DEMO DATA`: Curated schedules and station metadata.
- `SIMULATED DATA`: Local demonstration seat availability snapshots, fare estimates, and ML crowd indices.
- `HISTORICAL DATA`: Historical delay runs and waitlist outcomes.
- `USER REPORTED`: Voluntary passenger crowd reports (moderated, rate-limited, 24h expiry).
- `UNAVAILABLE`: Live train running status and live Tatkal quota when no authorized live feed is configured.
