"""FastAPI Application Gateway for RailSense Cloud."""
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from app.core.config import get_settings
from app.core.database import Base, engine, SessionLocal
from app.core.security import check_rate_limit
from app.data.seed_data import seed_database
from app.ml.train_models import ARTIFACTS_DIR, train_and_save_all_models
from app.api.v1.routes import router as v1_router
from app.services.cloud_service import record_request_metric

settings = get_settings()

REQ_COUNTER = Counter("railsense_http_requests_total", "Total HTTP requests", ["method", "path", "status"])
REQ_LATENCY = Histogram("railsense_http_request_duration_seconds", "HTTP request latency", ["path"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB schema & seed curated demo dataset
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

    # Ensure ML models are trained and persisted
    if not (ARTIFACTS_DIR / "crowd_rf_clf.joblib").exists():
        train_and_save_all_models()
    yield


app = FastAPI(
    title="RailSense Cloud API",
    description="Intelligent Railway Travel Planning, Seat Availability & Crowd Prediction Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def telemetry_and_security_middleware(request: Request, call_next):
    start = time.perf_counter()
    try:
        check_rate_limit(request, max_requests=180, window_seconds=60)
        response = await call_next(request)
    except Exception:
        elapsed_ms = (time.perf_counter() - start) * 1000
        record_request_metric(elapsed_ms, is_error=True)
        raise

    elapsed_s = time.perf_counter() - start
    elapsed_ms = elapsed_s * 1000
    record_request_metric(elapsed_ms, is_error=response.status_code >= 500)
    REQ_COUNTER.labels(request.method, request.url.path, str(response.status_code)).inc()
    REQ_LATENCY.labels(request.url.path).observe(elapsed_s)
    response.headers["X-RailSense-Instance"] = settings.INSTANCE_ID
    return response


@app.get("/metrics")
def prometheus_metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/")
def root():
    return {
        "service": settings.APP_NAME,
        "status": "online",
        "data_mode": settings.DATA_MODE,
        "docs_url": "/docs",
    }


app.include_router(v1_router)
