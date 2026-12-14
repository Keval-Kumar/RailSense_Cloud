"""Waitlist Confirmation Prediction Service with strict insufficient-data handling."""
from datetime import datetime, timezone
from typing import Dict, Any
import joblib
import pandas as pd
from sqlalchemy.orm import Session
from app.models.db_models import WaitlistOutcome
from app.ml.train_models import ARTIFACTS_DIR, train_and_save_all_models

_wl_clf = None


def _ensure_wl_model():
    global _wl_clf
    if _wl_clf is None:
        path = ARTIFACTS_DIR / "waitlist_clf.joblib"
        if not path.exists():
            train_and_save_all_models()
        _wl_clf = joblib.load(path)


def predict_waitlist_confirmation(
    db: Session,
    train_number: str,
    class_code: str,
    journey_date: str,
    days_before_departure: int,
    initial_wl: int,
) -> Dict[str, Any]:
    sample_count = (
        db.query(WaitlistOutcome)
        .filter(WaitlistOutcome.train_number == train_number)
        .count()
    )
    if sample_count < 20:
        return {
            "train_number": train_number,
            "class_code": class_code,
            "journey_date": journey_date,
            "confirmation_probability": None,
            "confidence": None,
            "historical_sample_size": sample_count,
            "contributing_factors": [],
            "status_message": "Confirmation prediction unavailable – historical outcome data is insufficient.",
            "freshness": {
                "source_type": "UNAVAILABLE",
                "source_name": "RailSense Waitlist ML Engine",
                "retrieved_at": datetime.now(timezone.utc),
                "journey_date": journey_date,
                "data_status": "UNAVAILABLE",
                "freshness_status": "INSUFFICIENT DATA",
            },
        }

    _ensure_wl_model()
    dt = datetime.strptime(journey_date, "%Y-%m-%d")
    is_weekend = 1 if dt.weekday() >= 4 else 0
    tier_map = {"SL": 1, "2S": 1, "3A": 2, "CC": 2, "2A": 3, "1A": 3, "EC": 3}
    class_tier = tier_map.get(class_code, 2)

    X = pd.DataFrame([{
        "days_before_departure": days_before_departure,
        "initial_wl": initial_wl,
        "class_tier": class_tier,
        "is_weekend": is_weekend,
    }])
    prob = round(float(_wl_clf.predict_proba(X)[0][1]), 2)
    factors = [
        f"Initial waitlist position: WL {initial_wl}",
        f"Lead time: {days_before_departure} days before departure",
        "Weekend travel demand factor" if is_weekend else "Weekday cancellation pattern",
    ]
    return {
        "train_number": train_number,
        "class_code": class_code,
        "journey_date": journey_date,
        "confirmation_probability": prob,
        "confidence": round(min(0.90, 0.55 + sample_count / 120.0), 2),
        "historical_sample_size": sample_count,
        "contributing_factors": factors,
        "status_message": f"Estimated {int(prob * 100)}% confirmation probability (historical ML estimate, not a guarantee).",
        "freshness": {
            "source_type": "HISTORICAL DATA",
            "source_name": "RailSense Waitlist ML Engine (RandomForest)",
            "retrieved_at": datetime.now(timezone.utc),
            "journey_date": journey_date,
            "data_status": "HISTORICAL DATA",
            "freshness_status": f"{sample_count} HISTORICAL OUTCOMES",
        },
    }
