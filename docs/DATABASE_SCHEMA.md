# Database Schema

Defined in `backend/app/models/db_models.py` with Alembic migration support (`backend/alembic/`).

## Core Tables
- `stations`: `code` (unique indexed), `name`, `city`, `state`, `aliases`, `latitude`, `longitude`, `zone`, `is_major_hub`.
- `trains`: `train_number` (unique indexed), `train_name`, `category`, `origin_station_code`, `destination_station_code`, `running_days`, `distance_km`, `general_coaches_count`.
- `train_routes`, `train_stops` (composite index `(train_number, stop_sequence)`), `train_classes`, `coach_composition`, `train_schedules`.
- `seat_availability_snapshots`: `train_number`, `from_station_code`, `to_station_code`, `journey_date`, `class_code`, `quota`, `availability_status`, `available_count`, `rac_number`, `wl_number`, freshness metadata.
- `fare_records`, `tatkal_information`.
- `historical_train_delays`, `waitlist_outcomes`.
- `crowd_observations` (with `is_flagged`, `flag_reason`, `expires_at`), `crowd_predictions`, `delay_predictions`.
- `users`, `user_preferences`, `search_history`, `data_providers`, `ingestion_jobs`, `system_logs`.

## Backup & Restore (PostgreSQL in Docker)
```bash
# Backup
docker exec railsense-postgres pg_dump -U railsense railsense_db > backup.sql

# Restore
cat backup.sql | docker exec -i railsense-postgres psql -U railsense -d railsense_db
```
