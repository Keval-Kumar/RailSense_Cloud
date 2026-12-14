"""ML training pipeline for RailSense Cloud:
1. General Coach Crowd Prediction (RandomForest + GradientBoosting comparison)
2. Waitlist Confirmation Probability Model (RandomForestClassifier)
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

CROWD_CATEGORIES = ["Low", "Moderate", "High", "Very High"]


def _generate_crowd_training_data(n_samples: int = 2400, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    day_of_week = rng.integers(0, 7, n_samples)
    is_weekend = (day_of_week >= 4).astype(int)  # Fri-Sun peak travel
    is_holiday_or_festival = rng.choice([0, 1], size=n_samples, p=[0.84, 0.16])
    departure_hour = rng.integers(0, 24, n_samples)
    is_peak_hour = (((departure_hour >= 6) & (departure_hour <= 9)) | ((departure_hour >= 17) & (departure_hour <= 22))).astype(int)
    route_popularity = rng.uniform(0.45, 1.0, n_samples)  # 0.45..1.0
    general_coaches = rng.choice([2, 3, 4], size=n_samples, p=[0.25, 0.45, 0.30])
    distance_km = rng.uniform(140, 600, n_samples)

    # Underlying crowd index formula with realistic noise
    raw_index = (
        22.0
        + 18.0 * is_weekend
        + 22.0 * is_holiday_or_festival
        + 14.0 * is_peak_hour
        + 28.0 * route_popularity
        - 5.5 * (general_coaches - 2)
        + 0.015 * distance_km
        + rng.normal(0, 6.5, n_samples)
    )
    crowd_index = np.clip(raw_index, 5, 98)

    def to_cat(idx: float) -> str:
        if idx < 35:
            return "Low"
        if idx < 60:
            return "Moderate"
        if idx < 80:
            return "High"
        return "Very High"

    category = [to_cat(x) for x in crowd_index]
    return pd.DataFrame({
        "day_of_week": day_of_week,
        "is_weekend": is_weekend,
        "is_holiday_or_festival": is_holiday_or_festival,
        "departure_hour": departure_hour,
        "is_peak_hour": is_peak_hour,
        "route_popularity": route_popularity,
        "general_coaches": general_coaches,
        "distance_km": distance_km,
        "crowd_index": crowd_index,
        "category": category,
    })


def _generate_waitlist_training_data(n_samples: int = 1200, seed: int = 99) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    days_before = rng.integers(1, 45, n_samples)
    initial_wl = rng.integers(1, 60, n_samples)
    class_tier = rng.choice([1, 2, 3], size=n_samples)  # 1: SL, 2: 3A, 3: 2A
    is_weekend = rng.choice([0, 1], size=n_samples, p=[0.6, 0.4])

    logit = 1.8 - 0.075 * initial_wl + 0.045 * days_before - 0.35 * is_weekend + 0.15 * (class_tier == 1)
    prob = 1 / (1 + np.exp(-logit))
    confirmed = (rng.random(n_samples) < prob).astype(int)
    return pd.DataFrame({
        "days_before_departure": days_before,
        "initial_wl": initial_wl,
        "class_tier": class_tier,
        "is_weekend": is_weekend,
        "confirmed": confirmed,
    })


def train_and_save_all_models() -> dict:
    """Train Crowd (RF + GB) and Waitlist (RF) models and persist artifacts."""
    df_crowd = _generate_crowd_training_data()
    feature_cols = [
        "day_of_week", "is_weekend", "is_holiday_or_festival",
        "departure_hour", "is_peak_hour", "route_popularity",
        "general_coaches", "distance_km"
    ]
    X = df_crowd[feature_cols]
    y_cls = df_crowd["category"]
    y_reg = df_crowd["crowd_index"]

    X_train, X_test, y_cls_train, y_cls_test, y_reg_train, y_reg_test = train_test_split(
        X, y_cls, y_reg, test_size=0.2, random_state=42, stratify=y_cls
    )

    rf_clf = RandomForestClassifier(n_estimators=120, max_depth=10, random_state=42)
    rf_clf.fit(X_train, y_cls_train)
    rf_preds = rf_clf.predict(X_test)

    rf_reg = RandomForestRegressor(n_estimators=120, max_depth=10, random_state=42)
    rf_reg.fit(X_train, y_reg_train)
    reg_preds = rf_reg.predict(X_test)

    gb_clf = GradientBoostingClassifier(n_estimators=100, max_depth=4, random_state=42)
    gb_clf.fit(X_train, y_cls_train)
    gb_preds = gb_clf.predict(X_test)

    # Waitlist model
    df_wl = _generate_waitlist_training_data()
    wl_cols = ["days_before_departure", "initial_wl", "class_tier", "is_weekend"]
    Xw_tr, Xw_te, yw_tr, yw_te = train_test_split(
        df_wl[wl_cols], df_wl["confirmed"], test_size=0.2, random_state=42
    )
    wl_clf = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
    wl_clf.fit(Xw_tr, yw_tr)
    wl_preds = wl_clf.predict(Xw_te)

    joblib.dump(rf_clf, ARTIFACTS_DIR / "crowd_rf_clf.joblib")
    joblib.dump(rf_reg, ARTIFACTS_DIR / "crowd_rf_reg.joblib")
    joblib.dump(gb_clf, ARTIFACTS_DIR / "crowd_gb_clf.joblib")
    joblib.dump(wl_clf, ARTIFACTS_DIR / "waitlist_clf.joblib")

    metrics = {
        "crowd_random_forest": {
            "accuracy": round(float(accuracy_score(y_cls_test, rf_preds)), 4),
            "f1_weighted": round(float(f1_score(y_cls_test, rf_preds, average="weighted")), 4),
            "index_mae": round(float(mean_absolute_error(y_reg_test, reg_preds)), 2),
            "feature_importances": {
                col: round(float(imp), 4) for col, imp in zip(feature_cols, rf_clf.feature_importances_)
            },
        },
        "crowd_gradient_boosting": {
            "accuracy": round(float(accuracy_score(y_cls_test, gb_preds)), 4),
            "f1_weighted": round(float(f1_score(y_cls_test, gb_preds, average="weighted")), 4),
        },
        "waitlist_random_forest": {
            "accuracy": round(float(accuracy_score(yw_te, wl_preds)), 4),
            "f1_weighted": round(float(f1_score(yw_te, wl_preds, average="weighted")), 4),
        },
        "training_samples": {
            "crowd": len(df_crowd),
            "waitlist": len(df_wl),
        },
    }
    (ARTIFACTS_DIR / "model_metrics.json").write_text(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    res = train_and_save_all_models()
    print(json.dumps(res, indent=2))
