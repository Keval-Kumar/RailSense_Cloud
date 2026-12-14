"""FastAPI v1 REST API routes for RailSense Cloud."""
import json
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import check_rate_limit
from app.models.db_models import Train, DataProvider, HistoricalTrainDelay
from app.ml.train_models import ARTIFACTS_DIR
from app.providers.local_demo_provider import demo_provider
from app.schemas.api_schemas import (
    CrowdPredictionRequest, DelayPredictionRequest, WaitlistPredictionRequest,
    RecommendationRequest, CrowdReportCreate
)
from app.services.train_service import search_stations, get_train_details
from app.services.availability_service import get_classes_availability, get_tatkal_guidance
from app.services.crowd_service import predict_general_crowd, submit_crowd_report, list_crowd_reports
from app.services.delay_service import predict_delay
from app.services.waitlist_service import predict_waitlist_confirmation
from app.services.recommendation_service import build_recommendations
from app.services.cloud_service import get_cloud_health

router = APIRouter(prefix="/api/v1", tags=["RailSense Cloud v1"])


@router.get("/stations/search")
def api_search_stations(
    q: str = Query(default="", max_length=60),
    limit: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    return {"stations": search_stations(db, q, limit)}


@router.get("/trains/between-stations")
def api_trains_between_stations(
    origin: str = Query(..., min_length=2),
    destination: str = Query(..., min_length=2),
    journey_date: str = Query(..., pattern=r"^\d{4}-\d{2}-\d{2}$"),
    passengers: int = Query(default=1, ge=1, le=6),
    preferred_class: str = Query(default="ALL"),
    preferred_time: str = Query(default="ANY"),
    preference: str = Query(default="best_overall"),
    db: Session = Depends(get_db),
):
    return build_recommendations(
        db, origin, destination, journey_date, passengers, preferred_class, preferred_time, preference
    )


@router.get("/trains/{train_number}")
def api_get_train(train_number: str, db: Session = Depends(get_db)):
    data = get_train_details(db, train_number)
    if not data:
        raise HTTPException(status_code=404, detail=f"Train {train_number} not found in configured dataset.")
    return data


@router.get("/trains/{train_number}/schedule")
def api_get_train_schedule(train_number: str, db: Session = Depends(get_db)):
    data = get_train_details(db, train_number)
    if not data:
        raise HTTPException(status_code=404, detail=f"Train {train_number} not found.")
    return {"train_number": train_number, "train_name": data["train_name"], "stops": data["stops"], "freshness": data["freshness"]}


@router.get("/trains/{train_number}/classes")
def api_get_train_classes(train_number: str, db: Session = Depends(get_db)):
    data = get_train_details(db, train_number)
    if not data:
        raise HTTPException(status_code=404, detail=f"Train {train_number} not found.")
    return {"train_number": train_number, "classes": data["classes"], "coaches": data["coaches"], "freshness": data["freshness"]}


@router.get("/availability")
def api_get_availability(
    train_number: str = Query(...),
    from_code: str = Query(...),
    to_code: str = Query(...),
    journey_date: str = Query(..., pattern=r"^\d{4}-\d{2}-\d{2}$"),
    passengers: int = Query(default=1, ge=1, le=6),
    db: Session = Depends(get_db),
):
    train = db.query(Train).filter(Train.train_number == train_number).first()
    if not train:
        raise HTTPException(status_code=404, detail="Train not found.")
    classes = get_classes_availability(db, train_number, from_code.upper(), to_code.upper(), journey_date, passengers, train.distance_km)
    return {"train_number": train_number, "journey_date": journey_date, "passengers": passengers, "classes": classes}


@router.get("/fare")
def api_get_fare(
    train_number: str = Query(...),
    from_code: str = Query(...),
    to_code: str = Query(...),
    class_code: str = Query(...),
    passengers: int = Query(default=1, ge=1, le=6),
    db: Session = Depends(get_db),
):
    train = db.query(Train).filter(Train.train_number == train_number).first()
    if not train:
        raise HTTPException(status_code=404, detail="Train not found.")
    fare = demo_provider.get_fare(db, train_number, from_code.upper(), to_code.upper(), class_code.upper(), train.distance_km)
    if fare.get("total_fare") is None:
        raise HTTPException(status_code=404, detail="Class fare not found for this train.")
    fare["passengers"] = passengers
    fare["total_cost_for_passengers"] = round(fare["total_fare"] * passengers, 0)
    return fare


@router.get("/tatkal")
def api_get_tatkal(
    train_number: str = Query(...),
    journey_date: str = Query(..., pattern=r"^\d{4}-\d{2}-\d{2}$"),
    boarding_code: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    res = get_tatkal_guidance(db, train_number, journey_date, boarding_code)
    if not res:
        raise HTTPException(status_code=404, detail="Train not found.")
    return res


@router.get("/running-status")
def api_get_running_status(
    train_number: str = Query(...),
    journey_date: str = Query(..., pattern=r"^\d{4}-\d{2}-\d{2}$"),
):
    return demo_provider.get_live_status(train_number, journey_date)


@router.post("/predictions/crowd")
def api_predict_crowd(req: CrowdPredictionRequest, db: Session = Depends(get_db)):
    return predict_general_crowd(db, req.train_number, req.journey_date, req.departure_hour, req.route_popularity)


@router.post("/predictions/delay")
def api_predict_delay(req: DelayPredictionRequest, db: Session = Depends(get_db)):
    return predict_delay(db, req.train_number, req.journey_date)


@router.post("/predictions/waitlist")
def api_predict_waitlist(req: WaitlistPredictionRequest, db: Session = Depends(get_db)):
    return predict_waitlist_confirmation(
        db, req.train_number, req.class_code, req.journey_date, req.days_before_departure, req.initial_wl
    )


@router.post("/recommendations")
def api_recommendations(req: RecommendationRequest, db: Session = Depends(get_db)):
    return build_recommendations(
        db, req.origin, req.destination, req.journey_date, req.passengers,
        req.preferred_class, req.preferred_time, req.preference
    )


@router.get("/analytics/overview")
def api_analytics_overview(
    train_number: str = Query(default="12608"),
    journey_date: str = Query(default="2026-12-25"),
    db: Session = Depends(get_db),
):
    detail = get_train_details(db, train_number)
    if not detail:
        raise HTTPException(status_code=404, detail="Train not found.")
    crowd = predict_general_crowd(db, train_number, journey_date)
    delay = predict_delay(db, train_number, journey_date)
    delays_hist = (
        db.query(HistoricalTrainDelay)
        .filter(HistoricalTrainDelay.train_number == train_number)
        .order_by(HistoricalTrainDelay.run_date.asc())
        .limit(14)
        .all()
    )
    classes = get_classes_availability(
        db, train_number, detail["origin_station_code"], detail["destination_station_code"],
        journey_date, 3, detail["distance_km"]
    )
    metrics_path = ARTIFACTS_DIR / "model_metrics.json"
    ml_metrics = json.loads(metrics_path.read_text()) if metrics_path.exists() else {}

    # 7-day crowd trend simulation for the selected train
    base_idx = crowd.get("crowd_index") or 55.0
    crowd_trend = [
        {"day": d, "crowd_index": round(min(98, max(15, base_idx + offset)), 1), "status": "SIMULATED DATA"}
        for d, offset in [("Mon", -14), ("Tue", -16), ("Wed", -12), ("Thu", -6), ("Fri", 8), ("Sat", 12), ("Sun", 10)]
    ]

    return {
        "train": detail,
        "crowd_prediction": crowd,
        "delay_prediction": delay,
        "delay_history": [{"date": h.run_date, "delay_minutes": h.delay_minutes, "status": h.source_type} for h in delays_hist],
        "crowd_trend": crowd_trend,
        "classes": classes,
        "ml_metrics": ml_metrics,
        "reports": [
            {
                "id": r.id,
                "train_number": r.train_number,
                "journey_date": r.journey_date,
                "station_or_segment": r.station_or_segment,
                "coach_type": r.coach_type,
                "crowd_level": r.crowd_level,
                "source_type": r.source_type,
                "is_flagged": r.is_flagged,
                "reported_at": r.reported_at.isoformat(),
            }
            for r in list_crowd_reports(db, train_number)
        ],
    }


@router.get("/cloud/health")
def api_cloud_health(db: Session = Depends(get_db)):
    return get_cloud_health(db)


@router.post("/crowd-reports")
def api_submit_crowd_report(req: CrowdReportCreate, request: Request, db: Session = Depends(get_db)):
    check_rate_limit(request, max_requests=20, window_seconds=60)
    client_ip = request.client.host if request.client else "unknown"
    obs = submit_crowd_report(
        db, req.train_number, req.journey_date, req.station_or_segment, req.coach_type, req.crowd_level, client_ip
    )
    return {
        "id": obs.id,
        "train_number": obs.train_number,
        "journey_date": obs.journey_date,
        "station_or_segment": obs.station_or_segment,
        "coach_type": obs.coach_type,
        "crowd_level": obs.crowd_level,
        "source_type": obs.source_type,
        "is_flagged": obs.is_flagged,
        "flag_reason": obs.flag_reason,
        "reported_at": obs.reported_at.isoformat(),
    }


@router.get("/crowd-reports")
def api_list_crowd_reports(train_number: Optional[str] = None, db: Session = Depends(get_db)):
    rows = list_crowd_reports(db, train_number)
    return {
        "reports": [
            {
                "id": r.id,
                "train_number": r.train_number,
                "journey_date": r.journey_date,
                "station_or_segment": r.station_or_segment,
                "coach_type": r.coach_type,
                "crowd_level": r.crowd_level,
                "source_type": r.source_type,
                "is_flagged": r.is_flagged,
                "flag_reason": r.flag_reason,
                "reported_at": r.reported_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.get("/data-sources/status")
def api_data_sources_status(db: Session = Depends(get_db)):
    providers = db.query(DataProvider).all()
    return {
        "providers": [
            {
                "provider_key": p.provider_key,
                "provider_name": p.provider_name,
                "mode": p.mode,
                "is_active": p.is_active,
                "status": p.status,
                "last_sync_at": p.last_sync_at.isoformat() if p.last_sync_at else None,
            }
            for p in providers
        ],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
