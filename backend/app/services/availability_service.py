"""Availability & Tatkal Service: multi-passenger seat fit + configurable Tatkal rules."""
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.models.db_models import Train, TrainClass, TrainStop
from app.providers.local_demo_provider import demo_provider

settings = get_settings()


def evaluate_passenger_fit(status: str, available_count: int | None, passengers: int, is_reserved: bool) -> str:
    if not is_reserved:
        return "UNRESERVED"
    if status == "AVAILABLE" and available_count is not None:
        if available_count >= passengers:
            return "ALL_CONFIRMED"
        if available_count > 0:
            return "PARTIAL_CONFIRMED"
    if status in ("RAC", "WL"):
        return "RAC_OR_WL"
    return "UNAVAILABLE"


def get_classes_availability(
    db: Session,
    train_number: str,
    from_code: str,
    to_code: str,
    journey_date: str,
    passengers: int,
    distance_km: float,
) -> List[Dict[str, Any]]:
    classes = db.query(TrainClass).filter(TrainClass.train_number == train_number).all()
    results = []
    for cls in classes:
        fare_info = demo_provider.get_fare(db, train_number, from_code, to_code, cls.class_code, distance_km)
        per_pax = fare_info.get("total_fare")
        total_pax = round(per_pax * passengers, 0) if per_pax is not None else None

        if not cls.is_reserved:
            results.append({
                "class_code": cls.class_code,
                "class_name": cls.class_name,
                "is_ac": cls.is_ac,
                "is_reserved": False,
                "availability_status": "UNRESERVED",
                "available_count": None,
                "rac_number": None,
                "wl_number": None,
                "passenger_fit_status": "UNRESERVED",
                "fare_per_passenger": per_pax,
                "total_fare_for_passengers": total_pax,
                "is_official_live": False,
                "quota": "GN",
                "freshness": {
                    "source_type": "DEMO DATA",
                    "source_name": "Unreserved Counter Fare Estimate",
                    "retrieved_at": datetime.now(timezone.utc),
                    "journey_date": journey_date,
                    "data_status": "DEMO DATA",
                    "freshness_status": "OPEN COUNTER TICKET",
                },
            })
            continue

        avail = demo_provider.get_availability(db, train_number, from_code, to_code, journey_date, cls.class_code)
        fit = evaluate_passenger_fit(avail["availability_status"], avail["available_count"], passengers, True)
        results.append({
            "class_code": cls.class_code,
            "class_name": cls.class_name,
            "is_ac": cls.is_ac,
            "is_reserved": True,
            "availability_status": avail["availability_status"],
            "available_count": avail["available_count"],
            "rac_number": avail["rac_number"],
            "wl_number": avail["wl_number"],
            "passenger_fit_status": fit,
            "fare_per_passenger": per_pax,
            "total_fare_for_passengers": total_pax,
            "is_official_live": False,
            "quota": "GN",
            "freshness": {
                "source_type": avail["source_type"],
                "source_name": avail["source_name"],
                "retrieved_at": avail["retrieved_at"],
                "journey_date": journey_date,
                "data_status": avail["data_status"],
                "freshness_status": avail["freshness_status"],
            },
        })
    return results


def get_tatkal_guidance(db: Session, train_number: str, journey_date: str, boarding_code: str | None = None) -> Dict[str, Any]:
    train = db.query(Train).filter(Train.train_number == train_number).first()
    if not train:
        return {}

    # Calculate origin departure date (if boarding stop is day 2, origin left 1 day earlier!)
    origin_offset_days = 0
    if boarding_code:
        b_stop = (
            db.query(TrainStop)
            .filter(TrainStop.train_number == train_number, TrainStop.station_code == boarding_code)
            .first()
        )
        if b_stop and b_stop.day_number and b_stop.day_number > 1:
            origin_offset_days = b_stop.day_number - 1

    boarding_dt = datetime.strptime(journey_date, "%Y-%m-%d")
    origin_dep_dt = boarding_dt - timedelta(days=origin_offset_days)
    tatkal_open_dt = origin_dep_dt - timedelta(days=settings.TATKAL_ADVANCE_DAYS)

    classes = db.query(TrainClass).filter(TrainClass.train_number == train_number, TrainClass.is_reserved == True).all()
    cls_infos = []
    for c in classes:
        t_stat = demo_provider.get_tatkal_status(db, train_number, c.class_code)
        cls_infos.append({
            "class_code": c.class_code,
            "is_ac": c.is_ac,
            "tatkal_booking_open_date": tatkal_open_dt.strftime("%Y-%m-%d"),
            "tatkal_booking_open_time": settings.TATKAL_AC_OPEN_TIME if c.is_ac else settings.TATKAL_NON_AC_OPEN_TIME,
            "origin_departure_date": origin_dep_dt.strftime("%Y-%m-%d"),
            "tatkal_quota_status": t_stat["tatkal_quota_status"],
            "estimated_tatkal_surcharge": t_stat["tatkal_surcharge"],
            "official_booking_url": "https://www.irctc.co.in/nget/train-search",
        })

    return {
        "train_number": train.train_number,
        "train_name": train.train_name,
        "origin_station": train.origin_station_code,
        "journey_date": journey_date,
        "policy_note": settings.TATKAL_POLICY_NOTE,
        "classes": cls_infos,
        "freshness": {
            "source_type": "DEMO DATA",
            "source_name": "RailSense Configurable Tatkal Rule Engine",
            "retrieved_at": datetime.now(timezone.utc),
            "journey_date": journey_date,
            "data_status": "DEMO DATA",
            "freshness_status": "RULE-BASED GUIDANCE",
        },
    }
