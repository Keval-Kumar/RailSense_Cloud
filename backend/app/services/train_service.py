"""Train Information Service: station autocomplete, train lookup, schedules, and route matching."""
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.core.redis_client import cache
from app.core.security import sanitize_query
from app.models.db_models import Station, Train, TrainStop, TrainClass, CoachComposition
from app.providers.local_demo_provider import demo_provider


def search_stations(db: Session, query: str, limit: int = 12) -> List[Dict[str, Any]]:
    q = sanitize_query(query, 60).lower()
    cache_key = f"stations:search:{q}:{limit}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    if not q:
        rows = db.query(Station).order_by(Station.is_major_hub.desc(), Station.name.asc()).limit(limit).all()
    else:
        pattern = f"%{q}%"
        rows = (
            db.query(Station)
            .filter(
                or_(
                    Station.code.ilike(pattern),
                    Station.name.ilike(pattern),
                    Station.city.ilike(pattern),
                    Station.aliases.ilike(pattern),
                )
            )
            .order_by(Station.is_major_hub.desc(), Station.name.asc())
            .limit(limit)
            .all()
        )
    res = [
        {
            "code": s.code,
            "name": s.name,
            "city": s.city,
            "state": s.state,
            "aliases": s.aliases,
            "zone": s.zone,
            "is_major_hub": s.is_major_hub,
        }
        for s in rows
    ]
    cache.set(cache_key, res, ttl_seconds=600)
    return res


def resolve_station_codes(db: Session, input_text: str) -> List[str]:
    """Resolve a city name, alias, or station code to matching station codes."""
    q = sanitize_query(input_text, 60).strip()
    if not q:
        return []
    exact = db.query(Station).filter(Station.code.ilike(q)).first()
    if exact:
        return [exact.code]
    pattern = f"%{q}%"
    matches = (
        db.query(Station)
        .filter(
            or_(
                Station.city.ilike(pattern),
                Station.name.ilike(pattern),
                Station.aliases.ilike(pattern),
            )
        )
        .all()
    )
    return [m.code for m in matches]


def parse_time_minutes(hhmm: Optional[str]) -> int:
    if not hhmm or hhmm in ("SRC", "DST"):
        return 0
    parts = hhmm.split(":")
    return int(parts[0]) * 60 + int(parts[1])


def compute_duration_minutes(dep_stop: TrainStop, arr_stop: TrainStop) -> int:
    dep_m = parse_time_minutes(dep_stop.departure_time)
    arr_m = parse_time_minutes(arr_stop.arrival_time)
    day_diff = max(0, (arr_stop.day_number or 1) - (dep_stop.day_number or 1))
    total = (day_diff * 1440) + arr_m - dep_m
    return max(30, total)


def format_duration(minutes: int) -> str:
    hrs, mins = divmod(minutes, 60)
    return f"{hrs}h {mins:02d}m"


def get_train_details(db: Session, train_number: str) -> Optional[Dict[str, Any]]:
    cache_key = f"train:detail:{train_number}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    data = demo_provider.get_train_schedule(db, train_number)
    if not data:
        return None
    train: Train = data["train"]
    stops: List[TrainStop] = data["stops"]
    station_map = {s.code: s.name for s in db.query(Station).all()}
    classes = db.query(TrainClass).filter(TrainClass.train_number == train_number).all()
    coaches = (
        db.query(CoachComposition)
        .filter(CoachComposition.train_number == train_number)
        .order_by(CoachComposition.position.asc())
        .all()
    )

    res = {
        "train_number": train.train_number,
        "train_name": train.train_name,
        "category": train.category,
        "origin_station_code": train.origin_station_code,
        "destination_station_code": train.destination_station_code,
        "running_days": train.running_days,
        "distance_km": train.distance_km,
        "avg_speed_kmph": train.avg_speed_kmph,
        "general_coaches_count": train.general_coaches_count,
        "has_pantry": train.has_pantry,
        "stops": [
            {
                "station_code": st.station_code,
                "station_name": station_map.get(st.station_code, st.station_code),
                "stop_sequence": st.stop_sequence,
                "arrival_time": st.arrival_time,
                "departure_time": st.departure_time,
                "halt_minutes": st.halt_minutes,
                "day_number": st.day_number,
                "distance_from_origin_km": st.distance_from_origin_km,
                "platform_number": st.platform_number,
                "booking_allowed": st.booking_allowed,
            }
            for st in stops
        ],
        "classes": [
            {
                "class_code": c.class_code,
                "class_name": c.class_name,
                "is_ac": c.is_ac,
                "is_reserved": c.is_reserved,
                "base_fare_per_km": c.base_fare_per_km,
            }
            for c in classes
        ],
        "coaches": [
            {
                "position": co.position,
                "coach_label": co.coach_label,
                "class_code": co.class_code,
                "capacity": co.capacity,
                "is_verified": co.is_verified,
            }
            for co in coaches
        ],
        "freshness": {
            "source_type": "DEMO DATA",
            "source_name": train.source_name,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "data_status": "DEMO DATA",
            "freshness_status": "CURATED SCHEDULE",
        },
    }
    cache.set(cache_key, res, ttl_seconds=300)
    return res
