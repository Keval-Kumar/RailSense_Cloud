"""Crowd Prediction Service: ML inference + passenger crowd reporting with moderation."""
from datetime import datetime, timedelta, timezone
import hashlib
from pathlib import Path
from typing import List, Optional, Dict, Any
import joblib
import pandas as pd
from sqlalchemy.orm import Session
from app.models.db_models import Train, CrowdObservation, CrowdPrediction
from app.ml.train_models import ARTIFACTS_DIR, train_and_save_all_models

_rf_clf = None
_rf_reg = None


def _ensure_models():
    global _rf_clf, _rf_reg
    if _rf_clf is None or _rf_reg is None:
        clf_path = ARTIFACTS_DIR / "crowd_rf_clf.joblib"
        reg_path = ARTIFACTS_DIR / "crowd_rf_reg.joblib"
        if not clf_path.exists() or not reg_path.exists():
            train_and_save_all_models()
        _rf_clf = joblib.load(clf_path)
        _rf_reg = joblib.load(reg_path)


HOLIDAY_DATES = {"2026-12-25", "2026-12-31", "2027-01-01", "2027-01-14", "2027-01-26"}


def predict_general_crowd(
    db: Session,
    train_number: str,
    journey_date: str,
    departure_hour: Optional[int] = None,
    route_popularity: Optional[float] = None,
) -> Dict[str, Any]:
    train = db.query(Train).filter(Train.train_number == train_number).first()
    if not train:
        return {
            "train_number": train_number,
            "journey_date": journey_date,
            "crowd_category": "Insufficient data",
            "crowd_index": None,
            "confidence": 0.0,
            "model_name": "RandomForestClassifier",
            "contributing_factors": ["Train not found in configured dataset"],
            "explanation": "Insufficient data to estimate general coach crowd for this train.",
            "general_coaches_count": None,
            "heatmap_label": "Illustrative train-level visualization (insufficient data)",
            "freshness": {
                "source_type": "UNAVAILABLE",
                "source_name": "RailSense Crowd ML Engine",
                "retrieved_at": datetime.now(timezone.utc),
                "journey_date": journey_date,
                "data_status": "UNAVAILABLE",
                "freshness_status": "UNAVAILABLE",
            },
        }

    if train.general_coaches_count == 0:
        return {
            "train_number": train_number,
            "journey_date": journey_date,
            "crowd_category": "Low",
            "crowd_index": 12.0,
            "confidence": 0.95,
            "model_name": "Rule + Coach Composition Check",
            "contributing_factors": ["All-reserved trainset (0 unreserved general coaches)"],
            "explanation": f"{train.train_name} is a fully reserved service with no unreserved general coaches.",
            "general_coaches_count": 0,
            "heatmap_label": "Illustrative train-level visualization (fully reserved service)",
            "freshness": {
                "source_type": "SIMULATED DATA",
                "source_name": "RailSense Crowd ML Engine",
                "retrieved_at": datetime.now(timezone.utc),
                "journey_date": journey_date,
                "data_status": "SIMULATED DATA",
                "freshness_status": "MODEL INFERENCE",
            },
        }

    _ensure_models()
    dt = datetime.strptime(journey_date, "%Y-%m-%d")
    dow = dt.weekday()
    is_weekend = 1 if dow >= 4 else 0
    is_holiday = 1 if journey_date in HOLIDAY_DATES else 0
    dep_hr = departure_hour if departure_hour is not None else 9
    is_peak = 1 if (6 <= dep_hr <= 9 or 17 <= dep_hr <= 22) else 0
    pop = route_popularity if route_popularity is not None else (0.88 if train.destination_station_code in ("MAS", "CBE") else 0.72)
    gen_coaches = train.general_coaches_count or 3

    features = pd.DataFrame([{
        "day_of_week": dow,
        "is_weekend": is_weekend,
        "is_holiday_or_festival": is_holiday,
        "departure_hour": dep_hr,
        "is_peak_hour": is_peak,
        "route_popularity": pop,
        "general_coaches": gen_coaches,
        "distance_km": train.distance_km,
    }])

    pred_cat = str(_rf_clf.predict(features)[0])
    probs = _rf_clf.predict_proba(features)[0]
    confidence = round(float(max(probs)), 2)
    pred_idx = round(float(_rf_reg.predict(features)[0]), 1)

    factors = []
    if is_holiday:
        factors.append("Public holiday / festival travel period")
    if is_weekend:
        factors.append("Weekend demand surge (Fri–Sun)")
    if is_peak:
        factors.append("Peak departure time window")
    if pop >= 0.8:
        factors.append("High corridor demand")
    factors.append(f"{gen_coaches} general/unreserved coaches in composition")

    explanation = (
        f"{pred_cat} crowd is estimated (index {pred_idx}/100, not actual seat count) because "
        + ", ".join(factors[:3]).lower()
        + "."
    )

    return {
        "train_number": train_number,
        "journey_date": journey_date,
        "crowd_category": pred_cat,
        "crowd_index": pred_idx,
        "confidence": confidence,
        "model_name": "RandomForestClassifier + RandomForestRegressor",
        "contributing_factors": factors,
        "explanation": explanation,
        "general_coaches_count": gen_coaches,
        "heatmap_label": "Illustrative train-level crowd visualization (not coach-by-coach live occupancy)",
        "freshness": {
            "source_type": "SIMULATED DATA",
            "source_name": "RailSense Crowd ML Engine (Scikit-learn RF)",
            "retrieved_at": datetime.now(timezone.utc),
            "journey_date": journey_date,
            "data_status": "SIMULATED DATA",
            "freshness_status": "MODEL INFERENCE",
        },
    }


def submit_crowd_report(
    db: Session,
    train_number: str,
    journey_date: str,
    station_or_segment: str,
    coach_type: str,
    crowd_level: str,
    client_ip: str,
) -> CrowdObservation:
    reporter_hash = hashlib.sha256(client_ip.encode()).hexdigest()[:16]
    # Duplicate detection within last 30 minutes
    recent_cutoff = datetime.now(timezone.utc) - timedelta(minutes=30)
    duplicate = (
        db.query(CrowdObservation)
        .filter(
            CrowdObservation.train_number == train_number,
            CrowdObservation.journey_date == journey_date,
            CrowdObservation.reporter_hash == reporter_hash,
            CrowdObservation.reported_at >= recent_cutoff,
        )
        .first()
    )
    is_flagged = False
    flag_reason = None
    if duplicate:
        is_flagged = True
        flag_reason = "Duplicate report from same source within 30 minutes"
    elif crowd_level not in ("Low", "Moderate", "High", "Very High"):
        is_flagged = True
        flag_reason = "Unrecognized crowd level category"

    idx_map = {"Low": 25, "Moderate": 50, "High": 75, "Very High": 92}
    obs = CrowdObservation(
        train_number=train_number,
        journey_date=journey_date,
        station_or_segment=station_or_segment,
        coach_type=coach_type,
        crowd_level=crowd_level,
        crowd_index=idx_map.get(crowd_level, 50),
        source_type="USER REPORTED",
        reporter_hash=reporter_hash,
        is_flagged=is_flagged,
        flag_reason=flag_reason,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
    )
    db.add(obs)
    db.commit()
    db.refresh(obs)
    return obs


def list_crowd_reports(db: Session, train_number: Optional[str] = None) -> List[CrowdObservation]:
    now = datetime.now(timezone.utc)
    q = db.query(CrowdObservation).filter(
        (CrowdObservation.expires_at.is_(None)) | (CrowdObservation.expires_at >= now)
    )
    if train_number:
        q = q.filter(CrowdObservation.train_number == train_number)
    return q.order_by(CrowdObservation.reported_at.desc()).limit(25).all()
