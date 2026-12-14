# Cloud Computing Concepts Demonstrated

This document maps core cloud computing principles to their concrete implementation in RailSense Cloud, clearly distinguishing **implemented** mechanisms from **local cloud simulation** fallbacks.

| Concept | Implementation in RailSense Cloud |
| :--- | :--- |
| **Distributed Computing** | Multi-container architecture separating Frontend, Nginx Gateway, stateless FastAPI API replicas (`backend-1`, `backend-2`), Background Worker, PostgreSQL, Redis, MinIO, and Prometheus. |
| **Service-Oriented Architecture (SOA)** | Domain logic is isolated into cohesive service modules (`train_service`, `availability_service`, `crowd_service`, `delay_service`, `waitlist_service`, `recommendation_service`, `cloud_service`) behind a REST API gateway. |
| **Virtualization & Containerization** | Every runtime tier is packaged into reproducible Docker images (`backend/Dockerfile`, `frontend/Dockerfile`) orchestrated by `docker-compose.yml` with isolated `backend_net` and `gateway_net` bridge networks. |
| **Cloud Storage** | S3-compatible object storage via **MinIO** (`backend/app/core/minio_client.py`) for model artifacts, CSV datasets, and backups, with automatic local filesystem fallback when MinIO is offline. |
| **Cloud Databases** | **PostgreSQL 16** (`postgres` container) with SQLAlchemy ORM and Alembic migrations (`backend/alembic/`), plus automatic **SQLite** fallback for zero-config local demonstrations. |
| **Load Balancing & Scalability** | **Nginx** (`infra/nginx/nginx.conf`) uses `least_conn` upstream routing across `backend-1` and `backend-2` to demonstrate horizontal scaling of stateless API workers. |
| **Caching & Resource Management** | **Redis 7** (`backend/app/core/redis_client.py`) caches station searches and train schedules with TTLs (never caching live reservation data beyond permitted freshness), with an in-memory TTL fallback. |
| **Fault Tolerance** | Graceful degradation: if PostgreSQL, Redis, or MinIO is unreachable in local dev, the app falls back to SQLite / memory cache / local storage without crashing. Container `HEALTHCHECK` and `restart: unless-stopped` policies handle service recovery. |
| **Cloud Security** | Environment-based secrets (`.env`), CORS allowlists, sliding-window API rate limiting (`security.py` + Nginx `limit_req`), input sanitization, and internal-only Docker network isolation (`backend_net` does not expose DB/MinIO ports publicly). |
| **Monitoring & Telemetry** | **Prometheus** (`infra/prometheus/prometheus.yml`) scrapes `/metrics` from both backend instances (`railsense_http_requests_total`, `railsense_http_request_duration_seconds`), surfaced in the Cloud Ops UI. |
| **Background Processing** | `backend/worker.py` runs periodic maintenance cycles to expire outdated passenger crowd reports and re-evaluate ML models. |

## Local Cloud Simulation vs Production Cloud
When running via `uvicorn` directly without Docker, `/api/v1/cloud/health` explicitly reports `"environment": "Local Cloud Simulation"` and shows fallback modes (`sqlite-fallback`, `memory-fallback`, `local-fs-fallback`). When running via `docker compose up`, it connects to real PostgreSQL, Redis, MinIO, Nginx, and Prometheus containers.
