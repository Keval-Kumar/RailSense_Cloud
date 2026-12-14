# Machine Learning Pipelines

All ML models are implemented in Python using `pandas`, `numpy`, and `scikit-learn` (`backend/app/ml/train_models.py`).

## 1. General Coach Crowd Prediction Engine
- **Models**:
  - `RandomForestClassifier` (120 estimators, max_depth=10) → predicts category: `Low`, `Moderate`, `High`, `Very High`.
  - `RandomForestRegressor` (120 estimators, max_depth=10) → predicts continuous Crowd Index (`0–100`).
  - `GradientBoostingClassifier` (100 estimators, max_depth=4) → trained alongside Random Forest for model benchmarking (`artifacts/model_metrics.json`).
- **Features**:
  - `day_of_week`, `is_weekend`, `is_holiday_or_festival`, `departure_hour`, `is_peak_hour`, `route_popularity`, `general_coaches`, `distance_km`.
- **Important Factual Guard**: The Crowd Index (`0–100`) is an **estimated crowding score**, not an exact headcount or vacant seat count. Trains with `0` general coaches (e.g., Shatabdi, Vande Bharat) bypass general crowd estimation with a rule-based check.

## 2. Historical Delay Analysis
- Computed over `historical_train_delays` records (`60` historical runs per train in the demo dataset) in `backend/app/services/delay_service.py`.
- Outputs `prob_over_15m`, `prob_over_30m`, `prob_over_60m`, `expected_delay_range`, `punctuality_score` (`0–100`), and `delay_risk` (`Low`, `Moderate`, `High`, or `Insufficient data` when `< 10` runs exist).

## 3. Waitlist Confirmation Probability Model
- `RandomForestClassifier` trained on `days_before_departure`, `initial_wl`, `class_tier`, and `is_weekend`.
- **Strict Insufficient-Data Guard**: If a train has `< 20` historical `waitlist_outcomes` records in the database, the API returns `confirmation_probability: null` and `"Confirmation prediction unavailable – historical outcome data is insufficient."`
