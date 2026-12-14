"""Recommendation & Boarding Station Intelligence Service."""
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.db_models import Station, TrainStop, SearchHistory
from app.providers.local_demo_provider import demo_provider
from app.services.train_service import (
    resolve_station_codes, compute_duration_minutes, format_duration, parse_time_minutes
)
from app.services.availability_service import get_classes_availability
from app.services.crowd_service import predict_general_crowd
from app.services.delay_service import predict_delay

DOW_ABBR = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def _evaluate_boarding_alternatives(
    db: Session,
    train_number: str,
    orig_boarding: TrainStop,
    alighting: TrainStop,
    journey_date: str,
    passengers: int,
    station_map: dict[str, Station],
) -> List[Dict[str, Any]]:
    stops = (
        db.query(TrainStop)
        .filter(
            TrainStop.train_number == train_number,
            TrainStop.stop_sequence > orig_boarding.stop_sequence,
            TrainStop.stop_sequence < alighting.stop_sequence,
            TrainStop.booking_allowed == True,
        )
        .order_by(TrainStop.stop_sequence.asc())
        .all()
    )
    alternatives = []
    for st in stops:
        dist_diff = round((st.distance_from_origin_km or 0) - (orig_boarding.distance_from_origin_km or 0), 1)
        if dist_diff > 90:
            continue  # Only evaluate practical metro/corridor boarding alternatives within 90km
        st_obj = station_map.get(st.station_code)
        if not st_obj:
            continue
        seg_dist = max(40.0, (alighting.distance_from_origin_km or 0) - (st.distance_from_origin_km or 0))
        cls_list = get_classes_availability(db, train_number, st.station_code, alighting.station_code, journey_date, passengers, seg_dist)
        confirmed_classes = [c for c in cls_list if c["passenger_fit_status"] == "ALL_CONFIRMED"]
        dur_min = compute_duration_minutes(st, alighting)

        suitability = 60.0 + (20.0 if confirmed_classes else 0.0) - (dist_diff * 0.25) + min(10.0, (st.halt_minutes or 2) * 1.5)
        alternatives.append({
            "station_code": st.station_code,
            "station_name": st_obj.name,
            "city": st_obj.city,
            "departure_time": st.departure_time or "",
            "halt_minutes": st.halt_minutes,
            "distance_from_original_km": dist_diff,
            "additional_travel_note": f"~{dist_diff:.0f} km along route from {orig_boarding.station_code}",
            "journey_duration_minutes": dur_min,
            "suitability_score": round(max(10.0, min(99.0, suitability)), 1),
            "legal_booking_supported": True,
            "booking_rule_note": "Valid scheduled stop. Booking from this station or changing boarding point before chart preparation is subject to railway rules.",
            "class_availability_summary": [
                {
                    "class_code": c["class_code"],
                    "availability_status": c["availability_status"],
                    "available_count": c["available_count"],
                    "passenger_fit_status": c["passenger_fit_status"],
                    "fare_per_passenger": c["fare_per_passenger"],
                }
                for c in cls_list if c["is_reserved"]
            ],
        })
    alternatives.sort(key=lambda x: x["suitability_score"], reverse=True)
    return alternatives[:3]


def _time_matches(dep_time: str, preferred_time: str) -> bool:
    if preferred_time == "ANY" or not dep_time:
        return True
    mins = parse_time_minutes(dep_time)
    hr = mins // 60
    if preferred_time == "MORNING":
        return 5 <= hr < 12
    if preferred_time == "AFTERNOON":
        return 12 <= hr < 17
    if preferred_time == "EVENING":
        return 17 <= hr < 21
    if preferred_time == "NIGHT":
        return hr >= 21 or hr < 5
    return True


def build_recommendations(
    db: Session,
    origin: str,
    destination: str,
    journey_date: str,
    passengers: int = 1,
    preferred_class: str = "ALL",
    preferred_time: str = "ANY",
    preference: str = "best_overall",
) -> Dict[str, Any]:
    origin_codes = resolve_station_codes(db, origin)
    dest_codes = resolve_station_codes(db, destination)

    # Record search history
    if origin_codes and dest_codes:
        db.add(SearchHistory(
            origin_code=origin_codes[0],
            destination_code=dest_codes[0],
            journey_date=journey_date,
            passengers=passengers,
            preference=preference,
        ))
        db.commit()

    if not origin_codes or not dest_codes:
        return {
            "origin": origin,
            "destination": destination,
            "journey_date": journey_date,
            "passengers": passengers,
            "date_specific_note": "Train availability and crowd predictions are date-specific.",
            "recommendations": [],
            "trains": [],
            "coverage_message": "One or both stations could not be matched in the configured station dataset.",
        }

    raw_matches = demo_provider.find_trains(db, origin_codes, dest_codes)
    if not raw_matches:
        return {
            "origin": origin,
            "destination": destination,
            "journey_date": journey_date,
            "passengers": passengers,
            "date_specific_note": "Train availability and crowd predictions are date-specific.",
            "recommendations": [],
            "trains": [],
            "coverage_message": "No direct trains found for this route in the configured dataset.",
        }

    dt = datetime.strptime(journey_date, "%Y-%m-%d")
    dow_name = DOW_ABBR[dt.weekday()]
    station_map = {s.code: s for s in db.query(Station).all()}

    train_items: List[Dict[str, Any]] = []
    for match in raw_matches:
        train = match["train"]
        b_stop: TrainStop = match["boarding_stop"]
        a_stop: TrainStop = match["alighting_stop"]

        runs_today = dow_name in (train.running_days or "")
        dep_time = b_stop.departure_time or b_stop.arrival_time or "00:00"
        arr_time = a_stop.arrival_time or a_stop.departure_time or "00:00"
        dur_min = compute_duration_minutes(b_stop, a_stop)
        seg_dist = max(40.0, round((a_stop.distance_from_origin_km or train.distance_km) - (b_stop.distance_from_origin_km or 0.0), 1))

        classes = get_classes_availability(
            db, train.train_number, b_stop.station_code, a_stop.station_code, journey_date, passengers, seg_dist
        )
        if preferred_class != "ALL":
            filtered = [c for c in classes if c["class_code"] == preferred_class]
            if filtered:
                classes = filtered

        dep_hr = parse_time_minutes(dep_time) // 60
        crowd_pred = predict_general_crowd(db, train.train_number, journey_date, departure_hour=dep_hr)
        delay_pred = predict_delay(db, train.train_number, journey_date)
        boarding_alts = _evaluate_boarding_alternatives(
            db, train.train_number, b_stop, a_stop, journey_date, passengers, station_map
        )

        train_items.append({
            "train_number": train.train_number,
            "train_name": train.train_name,
            "category": train.category,
            "origin_station_code": train.origin_station_code,
            "destination_station_code": train.destination_station_code,
            "boarding_station_code": b_stop.station_code,
            "alighting_station_code": a_stop.station_code,
            "departure_time": dep_time,
            "arrival_time": arr_time,
            "duration_minutes": dur_min,
            "duration_formatted": format_duration(dur_min),
            "distance_km": seg_dist,
            "running_days": train.running_days,
            "runs_on_selected_date": runs_today,
            "general_coaches_count": train.general_coaches_count,
            "classes": classes,
            "crowd_prediction": crowd_pred,
            "delay_prediction": delay_pred,
            "boarding_alternatives": boarding_alts,
            "freshness": {
                "source_type": "DEMO DATA",
                "source_name": train.source_name,
                "retrieved_at": datetime.now(timezone.utc),
                "journey_date": journey_date,
                "data_status": "DEMO DATA",
                "freshness_status": "CURATED SCHEDULE",
            },
        })

    # Score trains for recommendations (preferring trains that run on selected date)
    active_trains = [t for t in train_items if t["runs_on_selected_date"]] or train_items

    recommendations: List[Dict[str, Any]] = []

    def _best_class_for_train(t: Dict[str, Any], prefer_budget: bool = False) -> Dict[str, Any]:
        reserved = [c for c in t["classes"] if c["is_reserved"]]
        confirmed = [c for c in reserved if c["passenger_fit_status"] == "ALL_CONFIRMED"]
        pool = confirmed if confirmed else reserved or t["classes"]
        if prefer_budget:
            return min(pool, key=lambda c: c["fare_per_passenger"] or 99999)
        # Prefer confirmed class with lowest fare among confirmed
        return min(pool, key=lambda c: (0 if c["passenger_fit_status"] == "ALL_CONFIRMED" else 1, c["fare_per_passenger"] or 99999))

    def _overall_score(t: Dict[str, Any]) -> float:
        best_c = _best_class_for_train(t)
        avail_pts = 35.0 if best_c["passenger_fit_status"] == "ALL_CONFIRMED" else (18.0 if best_c["passenger_fit_status"] == "PARTIAL_CONFIRMED" else 8.0)
        punct_pts = t["delay_prediction"]["punctuality_score"] * 0.25
        dur_pts = max(0.0, 25.0 - (t["duration_minutes"] / 35.0))
        time_pts = 10.0 if _time_matches(t["departure_time"], preferred_time) else 0.0
        crowd_pts = max(0.0, 15.0 - ((t["crowd_prediction"]["crowd_index"] or 50.0) * 0.12))
        return round(avail_pts + punct_pts + dur_pts + time_pts + crowd_pts, 1)

    best_overall = max(active_trains, key=_overall_score)
    bo_cls = _best_class_for_train(best_overall)
    avail_desc = (
        f"has confirmed availability ({bo_cls['available_count']} seats) for {passengers} passenger(s) in {bo_cls['class_code']}"
        if bo_cls["passenger_fit_status"] == "ALL_CONFIRMED"
        else f"is evaluated on travel time ({best_overall['duration_formatted']}) and punctuality ({best_overall['delay_prediction']['punctuality_score']}/100)"
    )
    recommendations.append({
        "category": "BEST_OVERALL",
        "title": "Best Overall Journey",
        "train_number": best_overall["train_number"],
        "train_name": best_overall["train_name"],
        "recommended_class": bo_cls["class_code"],
        "recommended_boarding_station": best_overall["boarding_station_code"],
        "score": _overall_score(best_overall),
        "explanation": (
            f"{best_overall['train_name']} ({best_overall['train_number']}) is recommended because {bo_cls['class_code']} "
            f"{avail_desc}, its historical delay risk is {best_overall['delay_prediction']['delay_risk']}, "
            f"and it completes the journey in {best_overall['duration_formatted']}."
        ),
    })

    # Best seat chance
    def _seat_score(t: Dict[str, Any]) -> tuple:
        confirmed = [c for c in t["classes"] if c["passenger_fit_status"] == "ALL_CONFIRMED"]
        max_avail = max([c["available_count"] or 0 for c in confirmed], default=0)
        return (1 if confirmed else 0, max_avail, t["delay_prediction"]["punctuality_score"])

    best_seat = max(active_trains, key=_seat_score)
    bs_cls = max(best_seat["classes"], key=lambda c: (1 if c["passenger_fit_status"] == "ALL_CONFIRMED" else 0, c["available_count"] or 0))
    recommendations.append({
        "category": "BEST_SEAT_CHANCE",
        "title": "Best Chance of Getting a Seat",
        "train_number": best_seat["train_number"],
        "train_name": best_seat["train_name"],
        "recommended_class": bs_cls["class_code"],
        "recommended_boarding_station": best_seat["boarding_station_code"],
        "score": float(bs_cls["available_count"] or 0),
        "explanation": (
            f"{best_seat['train_name']} ({bs_cls['class_code']}) offers {bs_cls['availability_status']}"
            + (f" ({bs_cls['available_count']} seats)" if bs_cls["available_count"] else "")
            + f" for {passengers} passenger(s) in the local demo snapshot."
        ),
    })

    # Best budget
    best_budget = min(active_trains, key=lambda t: min((c["fare_per_passenger"] or 99999 for c in t["classes"] if c["is_reserved"]), default=99999))
    bb_cls = _best_class_for_train(best_budget, prefer_budget=True)
    recommendations.append({
        "category": "BEST_BUDGET",
        "title": "Best Budget Option",
        "train_number": best_budget["train_number"],
        "train_name": best_budget["train_name"],
        "recommended_class": bb_cls["class_code"],
        "recommended_boarding_station": best_budget["boarding_station_code"],
        "score": float(bb_cls["total_fare_for_passengers"] or 0),
        "explanation": (
            f"{best_budget['train_name']} in {bb_cls['class_code']} has an estimated fare of "
            f"₹{bb_cls['fare_per_passenger']:.0f}/passenger (₹{bb_cls['total_fare_for_passengers']:.0f} total for {passengers})."
        ),
    })

    # Fastest, Least Crowded, Most Reliable
    fastest = min(active_trains, key=lambda t: t["duration_minutes"])
    least_crowded = min(active_trains, key=lambda t: t["crowd_prediction"]["crowd_index"] or 50.0)
    most_reliable = max(active_trains, key=lambda t: t["delay_prediction"]["punctuality_score"])

    recommendations.extend([
        {
            "category": "FASTEST",
            "title": "Fastest Train",
            "train_number": fastest["train_number"],
            "train_name": fastest["train_name"],
            "recommended_class": fastest["classes"][0]["class_code"],
            "recommended_boarding_station": fastest["boarding_station_code"],
            "score": float(fastest["duration_minutes"]),
            "explanation": f"Completes the {fastest['distance_km']:.0f} km journey in {fastest['duration_formatted']}.",
        },
        {
            "category": "LEAST_CROWDED",
            "title": "Least Crowded Estimated",
            "train_number": least_crowded["train_number"],
            "train_name": least_crowded["train_name"],
            "recommended_class": "GN" if least_crowded["general_coaches_count"] else least_crowded["classes"][0]["class_code"],
            "recommended_boarding_station": least_crowded["boarding_station_code"],
            "score": float(least_crowded["crowd_prediction"]["crowd_index"] or 0),
            "explanation": least_crowded["crowd_prediction"]["explanation"],
        },
        {
            "category": "MOST_RELIABLE",
            "title": "Most Reliable Historically",
            "train_number": most_reliable["train_number"],
            "train_name": most_reliable["train_name"],
            "recommended_class": most_reliable["classes"][0]["class_code"],
            "recommended_boarding_station": most_reliable["boarding_station_code"],
            "score": float(most_reliable["delay_prediction"]["punctuality_score"]),
            "explanation": f"Historical punctuality score {most_reliable['delay_prediction']['punctuality_score']}/100 across {most_reliable['delay_prediction']['sample_size']} recorded runs.",
        },
    ])

    return {
        "origin": origin,
        "destination": destination,
        "journey_date": journey_date,
        "passengers": passengers,
        "date_specific_note": "Train running days, seat availability, and crowd estimates are date-specific.",
        "recommendations": recommendations,
        "trains": train_items,
        "coverage_message": None,
    }
