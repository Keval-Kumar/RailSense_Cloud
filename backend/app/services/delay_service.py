"""Delay Prediction Service: historical running analysis & punctuality scoring."""
from datetime import datetime, timezone
from typing import Dict, Any
from sqlalchemy.orm import Session
from app.providers.local_demo_provider import demo_provider


def predict_delay(db: Session, train_number: str, journey_date: str) -> Dict[str, Any]:
    history = demo_provider.get_historical_delays(db, train_number)
    live_info = demo_provider.get_live_status(train_number, journey_date)

    if len(history) < 10:
        return {
            "train_number": train_number,
            "journey_date": journey_date,
            "prob_over_15m": 0.0,
            "prob_over_30m": 0.0,
            "prob_over_60m": 0.0,
            "expected_delay_range": "Insufficient data",
            "punctuality_score": 0.0,
            "delay_risk": "Insufficient data",
            "sample_size": len(history),
            "confidence": 0.0,
            "live_running_status": live_info["live_running_status"],
            "freshness": {
                "source_type": "UNAVAILABLE",
                "source_name": "RailSense Delay Analytics",
                "retrieved_at": datetime.now(timezone.utc),
                "journey_date": journey_date,
                "data_status": "UNAVAILABLE",
                "freshness_status": "INSUFFICIENT HISTORY",
            },
        }

    dt = datetime.strptime(journey_date, "%Y-%m-%d")
    dow = dt.weekday()
    # Filter or weight same-day-of-week runs
    same_dow = [h for h in history if h["day_of_week"] == dow]
    subset = same_dow if len(same_dow) >= 5 else history

    delays = [h["delay_minutes"] for h in subset]
    n = len(delays)
    p15 = round(sum(1 for d in delays if d > 15) / n, 2)
    p30 = round(sum(1 for d in delays if d > 30) / n, 2)
    p60 = round(sum(1 for d in delays if d > 60) / n, 2)
    avg_delay = sum(delays) / n
    punctuality = round(max(0.0, min(100.0, 100.0 - (avg_delay * 1.6))), 1)

    if p30 < 0.15 and avg_delay < 12:
        risk = "Low"
    elif p30 < 0.35 and avg_delay < 25:
        risk = "Moderate"
    else:
        risk = "High"

    low_est = max(0, int(avg_delay * 0.5))
    high_est = max(low_est + 5, int(avg_delay * 1.5))

    return {
        "train_number": train_number,
        "journey_date": journey_date,
        "prob_over_15m": p15,
        "prob_over_30m": p30,
        "prob_over_60m": p60,
        "expected_delay_range": f"{low_est}–{high_est} mins (historical avg {avg_delay:.0f}m)",
        "punctuality_score": punctuality,
        "delay_risk": risk,
        "sample_size": len(history),
        "confidence": round(min(0.95, 0.55 + len(history) / 150.0), 2),
        "live_running_status": live_info["live_running_status"],
        "freshness": {
            "source_type": "HISTORICAL DATA",
            "source_name": "RailSense Historical Delay Dataset",
            "retrieved_at": datetime.now(timezone.utc),
            "journey_date": journey_date,
            "data_status": "HISTORICAL DATA",
            "freshness_status": f"{len(history)} HISTORICAL RUNS",
        },
    }
