# RailSense Cloud
### Intelligent Railway Travel Planning, Seat Availability & Crowd Prediction Platform
> *"Don't just find a train. Find the smartest way to travel."*

RailSense Cloud is a final-year **B.E. CSE (Data Science) Cloud Computing** project that combines a distributed cloud-native microservice architecture with Scikit-learn machine learning pipelines to provide explainable railway journey recommendations.

## Key Features
- **3D Interactive Train Control Center**: Procedural Three.js wireframe Indian passenger train with coach selection, metric color modes (Crowd / Class / Delay), perspective railway grid, reduced-motion mode, and 2D WebGL fallback.
- **Intelligent Journey Recommendations**: Evaluates Best Overall, Best Seat Chance, Best Budget, Fastest, Least Crowded, and Most Reliable trains with plain-English explanations and multi-passenger (`1–6` pax) seat-fit checks.
- **Smart Boarding Station Intelligence**: Evaluates valid scheduled intermediate stops (e.g., `KJM`, `BWT`) when primary hubs are waitlisted, respecting railway booking rules.
- **General Coach Crowd Prediction Engine**: Scikit-learn `RandomForestClassifier`, `RandomForestRegressor`, and `GradientBoostingClassifier` predicting crowd category & 0–100 crowd index, plus moderated voluntary passenger crowd reports.
- **Historical Delay & Waitlist ML**: Historical punctuality scoring and waitlist confirmation probability (explicitly showing *insufficient data* when historical samples are below threshold).
- **Tatkal Guidance**: Configurable IRCTC policy rules calculating Tatkal booking open dates from the train's **originating station departure date** (10:00 AM AC, 11:00 AM Non-AC).
- **Cloud Operations Dashboard**: Live service health, Nginx load-balanced API cluster, PostgreSQL (with SQLite fallback), Redis cache (with memory fallback), MinIO object storage, background worker, and Prometheus `/metrics`.

## Quick Start (Local Development)

### 1. Backend (FastAPI + ML + SQLite/PostgreSQL)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\python.exe -m app.ml.train_models
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
API docs: `http://localhost:8000/docs`

### 2. Frontend (React + Vite + Three.js)
```powershell
cd frontend
npm install
npm run dev
```
App URL: `http://localhost:5173`

### 3. Full Distributed Cloud Stack (Docker Compose)
```powershell
cp .env.example .env
docker compose up --build
```
- Frontend: `http://localhost:5173`
- Nginx API Gateway (load-balancing `backend-1` & `backend-2`): `http://localhost:8000`
- Prometheus: `http://localhost:9090`

## Testing
```powershell
# Backend Pytest
cd backend
.\.venv\Scripts\pytest.exe -v

# Frontend Vitest
cd frontend
npm test
```

## Documentation Index
- [System Architecture](docs/SYSTEM_ARCHITECTURE.md)
- [Cloud Computing Concepts](docs/CLOUD_COMPUTING_CONCEPTS.md)
- [Machine Learning Pipelines](docs/MACHINE_LEARNING.md)
- [Data Sources & Freshness](docs/DATA_SOURCES.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Deployment Guide (Netlify + Docker)](docs/DEPLOYMENT.md)
- [Testing Guide](docs/TESTING.md)
- [Project Limitations](docs/PROJECT_LIMITATIONS.md)
