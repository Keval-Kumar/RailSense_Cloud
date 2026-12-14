# Deployment Guide

## 1. Frontend Deployment on Netlify
Netlify hosts the static React + Vite SPA (`frontend/netlify.toml` is pre-configured):
- **Base directory**: `frontend`
- **Build command**: `npm run build`
- **Publish directory**: `dist`
- **SPA Redirect**: `/* -> /index.html (200)` (configured in `frontend/netlify.toml`)
- **Environment Variable**: Set `VITE_API_BASE_URL` to your deployed FastAPI backend URL (e.g., `https://api.railsense-cloud.example.com`).

> Note: Persistent FastAPI, PostgreSQL, Redis, and Docker containers are **not** run on Netlify static hosting; deploy the backend separately (e.g., Render, Railway, Fly.io, or a cloud VM) with managed PostgreSQL.

## 2. Full Stack via Docker Compose (Local / VM)
```bash
cp .env.example .env
docker compose up --build -d
```
Services started:
- `postgres` (PostgreSQL 16, internal `backend_net`)
- `redis` (Redis 7, internal `backend_net`)
- `minio` (MinIO S3 storage, internal `backend_net`)
- `backend-1` & `backend-2` (2 horizontally scaled FastAPI replicas)
- `worker` (Background maintenance & ML evaluation worker)
- `nginx` (API gateway on port `8000`)
- `prometheus` (Metrics scraper on port `9090`)
- `frontend` (Nginx-served React SPA on port `5173`)
