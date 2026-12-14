"""Cloud Operations & Health Service: tracks service statuses, DB, Redis, MinIO, ML, and request metrics."""
import time
from datetime import datetime, timezone
from typing import Dict, Any
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.core.database import DB_BACKEND_TYPE
from app.core.redis_client import cache
from app.core.minio_client import object_storage
from app.models.db_models import IngestionJob, DataProvider

settings = get_settings()
START_TIME = time.time()

# In-process request telemetry
METRICS_STATE = {
    "total_requests": 0,
    "error_count": 0,
    "avg_latency_ms": 0.0,
    "last_request_trace": [],
}


def record_request_metric(latency_ms: float, is_error: bool = False):
    n = METRICS_STATE["total_requests"]
    METRICS_STATE["total_requests"] = n + 1
    if is_error:
        METRICS_STATE["error_count"] += 1
    METRICS_STATE["avg_latency_ms"] = round(
        ((METRICS_STATE["avg_latency_ms"] * n) + latency_ms) / (n + 1), 2
    )


def get_cloud_health(db: Session) -> Dict[str, Any]:
    db_ok = False
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    jobs = db.query(IngestionJob).order_by(IngestionJob.started_at.desc()).limit(5).all()
    providers = db.query(DataProvider).all()

    return {
        "environment": "Local Cloud Simulation" if settings.APP_ENV == "development" else settings.APP_ENV,
        "instance_id": settings.INSTANCE_ID,
        "data_mode": settings.DATA_MODE,
        "uptime_seconds": round(time.time() - START_TIME, 1),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "services": {
            "api_gateway": {"status": "healthy", "instance": settings.INSTANCE_ID},
            "database": {"status": "connected" if db_ok else "error", "backend": DB_BACKEND_TYPE},
            "cache": cache.health(),
            "object_storage": object_storage.health(),
            "ml_crowd_engine": {"status": "ready", "model": "RandomForest + GradientBoosting"},
            "delay_analytics": {"status": "ready"},
            "recommendation_engine": {"status": "ready"},
        },
        "telemetry": {
            "total_requests": METRICS_STATE["total_requests"],
            "error_count": METRICS_STATE["error_count"],
            "avg_latency_ms": METRICS_STATE["avg_latency_ms"],
        },
        "background_jobs": [
            {
                "job_name": j.job_name,
                "status": j.status,
                "records_processed": j.records_processed,
                "details": j.details,
            }
            for j in jobs
        ],
        "data_providers": [
            {
                "provider_key": p.provider_key,
                "provider_name": p.provider_name,
                "mode": p.mode,
                "status": p.status,
            }
            for p in providers
        ],
    }
