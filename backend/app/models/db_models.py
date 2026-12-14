"""SQLAlchemy ORM models for RailSense Cloud."""
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.core.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Station(Base):
    __tablename__ = "stations"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)
    city = Column(String(80), nullable=False, index=True)
    state = Column(String(60), nullable=False)
    aliases = Column(String(255), default="")
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    zone = Column(String(20), default="SWR")
    is_major_hub = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)


class Train(Base):
    __tablename__ = "trains"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), unique=True, nullable=False, index=True)
    train_name = Column(String(140), nullable=False)
    category = Column(String(40), nullable=False)  # Superfast, Shatabdi, Vande Bharat, Express, Mail
    origin_station_code = Column(String(10), ForeignKey("stations.code"), nullable=False)
    destination_station_code = Column(String(10), ForeignKey("stations.code"), nullable=False)
    running_days = Column(String(30), nullable=False)  # e.g., "Mon,Tue,Wed,Thu,Fri,Sat,Sun"
    distance_km = Column(Float, nullable=False)
    avg_speed_kmph = Column(Float, nullable=True)
    general_coaches_count = Column(Integer, nullable=True)
    has_pantry = Column(Boolean, default=False)
    source_type = Column(String(30), default="DEMO DATA")
    source_name = Column(String(100), default="RailSense Curated Dataset")
    retrieved_at = Column(DateTime(timezone=True), default=utc_now)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    stops = relationship("TrainStop", back_populates="train", cascade="all, delete-orphan")
    classes = relationship("TrainClass", back_populates="train", cascade="all, delete-orphan")
    coaches = relationship("CoachComposition", back_populates="train", cascade="all, delete-orphan")


class TrainRoute(Base):
    __tablename__ = "train_routes"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), ForeignKey("trains.train_number"), nullable=False, index=True)
    route_name = Column(String(160), nullable=False)
    corridor_code = Column(String(40), nullable=False, index=True)
    total_stops = Column(Integer, nullable=False)
    total_distance_km = Column(Float, nullable=False)


class TrainStop(Base):
    __tablename__ = "train_stops"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), ForeignKey("trains.train_number"), nullable=False, index=True)
    station_code = Column(String(10), ForeignKey("stations.code"), nullable=False, index=True)
    stop_sequence = Column(Integer, nullable=False)
    arrival_time = Column(String(10), nullable=True)  # HH:MM or "SRC"
    departure_time = Column(String(10), nullable=True)  # HH:MM or "DST"
    halt_minutes = Column(Integer, default=0)
    day_number = Column(Integer, default=1)
    distance_from_origin_km = Column(Float, default=0.0)
    platform_number = Column(String(10), nullable=True)
    booking_allowed = Column(Boolean, default=True)

    train = relationship("Train", back_populates="stops")
    __table_args__ = (Index("idx_stop_train_seq", "train_number", "stop_sequence"),)


class TrainClass(Base):
    __tablename__ = "train_classes"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), ForeignKey("trains.train_number"), nullable=False, index=True)
    class_code = Column(String(10), nullable=False)  # GN, 2S, SL, 3A, 2A, 1A, CC, EC
    class_name = Column(String(60), nullable=False)
    is_ac = Column(Boolean, default=False)
    is_reserved = Column(Boolean, default=True)
    base_fare_per_km = Column(Float, nullable=False)

    train = relationship("Train", back_populates="classes")


class CoachComposition(Base):
    __tablename__ = "coach_composition"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), ForeignKey("trains.train_number"), nullable=False, index=True)
    position = Column(Integer, nullable=False)
    coach_label = Column(String(10), nullable=False)  # ENG, GS1, S1, B1, A1, SLR
    class_code = Column(String(10), nullable=False)
    capacity = Column(Integer, nullable=True)
    is_verified = Column(Boolean, default=True)

    train = relationship("Train", back_populates="coaches")


class TrainSchedule(Base):
    __tablename__ = "train_schedules"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), ForeignKey("trains.train_number"), nullable=False, index=True)
    effective_from = Column(String(20), default="2026-01-01")
    effective_to = Column(String(20), default="2026-12-31")
    schedule_version = Column(String(20), default="v1.0-demo")
    data_status = Column(String(30), default="DEMO DATA")


class SeatAvailabilitySnapshot(Base):
    __tablename__ = "seat_availability_snapshots"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), ForeignKey("trains.train_number"), nullable=False, index=True)
    from_station_code = Column(String(10), nullable=False)
    to_station_code = Column(String(10), nullable=False)
    journey_date = Column(String(20), nullable=False, index=True)
    class_code = Column(String(10), nullable=False)
    quota = Column(String(10), default="GN")
    availability_status = Column(String(40), nullable=False)  # AVAILABLE, RAC, WL, UNAVAILABLE
    available_count = Column(Integer, nullable=True)
    rac_number = Column(Integer, nullable=True)
    wl_number = Column(Integer, nullable=True)
    source_type = Column(String(30), default="SIMULATED DATA")
    source_name = Column(String(100), default="RailSense Local Demo Adapter")
    data_status = Column(String(30), default="SIMULATED DATA")
    freshness_status = Column(String(30), default="DEMO SNAPSHOT")
    retrieved_at = Column(DateTime(timezone=True), default=utc_now)


class FareRecord(Base):
    __tablename__ = "fare_records"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), ForeignKey("trains.train_number"), nullable=False, index=True)
    from_station_code = Column(String(10), nullable=False)
    to_station_code = Column(String(10), nullable=False)
    class_code = Column(String(10), nullable=False)
    base_fare = Column(Float, nullable=False)
    reservation_charge = Column(Float, default=0.0)
    superfast_charge = Column(Float, default=0.0)
    gst_amount = Column(Float, default=0.0)
    tatkal_surcharge = Column(Float, default=0.0)
    total_fare = Column(Float, nullable=False)
    is_official_live = Column(Boolean, default=False)
    source_type = Column(String(30), default="SIMULATED DATA")
    retrieved_at = Column(DateTime(timezone=True), default=utc_now)


class TatkalInformation(Base):
    __tablename__ = "tatkal_information"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), ForeignKey("trains.train_number"), nullable=False, index=True)
    class_code = Column(String(10), nullable=False)
    tatkal_available = Column(Boolean, default=True)
    tatkal_quota_status = Column(String(40), default="UNAVAILABLE")
    tatkal_surcharge = Column(Float, default=0.0)
    policy_version = Column(String(30), default="IRCTC-2026")
    updated_at = Column(DateTime(timezone=True), default=utc_now)


class HistoricalTrainDelay(Base):
    __tablename__ = "historical_train_delays"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), ForeignKey("trains.train_number"), nullable=False, index=True)
    station_code = Column(String(10), nullable=False)
    run_date = Column(String(20), nullable=False)
    day_of_week = Column(Integer, nullable=False)  # 0=Mon..6=Sun
    season = Column(String(20), nullable=False)  # Winter, Summer, Monsoon, Post-Monsoon
    scheduled_arrival_min = Column(Integer, nullable=False)
    actual_arrival_min = Column(Integer, nullable=False)
    delay_minutes = Column(Integer, nullable=False)
    source_type = Column(String(30), default="HISTORICAL DATA")


class CrowdObservation(Base):
    __tablename__ = "crowd_observations"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), nullable=False, index=True)
    journey_date = Column(String(20), nullable=False)
    station_or_segment = Column(String(60), nullable=False)
    coach_type = Column(String(20), default="GENERAL")
    crowd_level = Column(String(30), nullable=False)  # Low, Moderate, High, Very High
    crowd_index = Column(Integer, nullable=True)
    source_type = Column(String(30), default="USER REPORTED")
    reporter_hash = Column(String(64), nullable=True)
    is_flagged = Column(Boolean, default=False)
    flag_reason = Column(String(120), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    reported_at = Column(DateTime(timezone=True), default=utc_now)


class CrowdPrediction(Base):
    __tablename__ = "crowd_predictions"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), nullable=False, index=True)
    journey_date = Column(String(20), nullable=False)
    crowd_category = Column(String(30), nullable=False)
    crowd_index = Column(Float, nullable=True)
    confidence = Column(Float, nullable=False)
    model_name = Column(String(60), nullable=False)
    explanation = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)


class WaitlistOutcome(Base):
    __tablename__ = "waitlist_outcomes"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), nullable=False, index=True)
    class_code = Column(String(10), nullable=False)
    journey_date = Column(String(20), nullable=False)
    days_before_departure = Column(Integer, nullable=False)
    initial_wl = Column(Integer, nullable=False)
    confirmed = Column(Boolean, nullable=False)
    source_type = Column(String(30), default="HISTORICAL DATA")


class DelayPrediction(Base):
    __tablename__ = "delay_predictions"
    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), nullable=False, index=True)
    journey_date = Column(String(20), nullable=False)
    prob_over_15m = Column(Float, nullable=False)
    prob_over_30m = Column(Float, nullable=False)
    prob_over_60m = Column(Float, nullable=False)
    punctuality_score = Column(Float, nullable=False)
    delay_risk = Column(String(30), nullable=False)
    sample_size = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(160), unique=True, nullable=False, index=True)
    full_name = Column(String(100), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)


class UserPreference(Base):
    __tablename__ = "user_preferences"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    preferred_class = Column(String(10), default="ALL")
    travel_priority = Column(String(30), default="best_overall")
    reduced_motion = Column(Boolean, default=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now)


class SearchHistory(Base):
    __tablename__ = "search_history"
    id = Column(Integer, primary_key=True, index=True)
    origin_code = Column(String(10), nullable=False)
    destination_code = Column(String(10), nullable=False)
    journey_date = Column(String(20), nullable=False)
    passengers = Column(Integer, default=1)
    preference = Column(String(30), default="best_overall")
    created_at = Column(DateTime(timezone=True), default=utc_now)


class DataProvider(Base):
    __tablename__ = "data_providers"
    id = Column(Integer, primary_key=True, index=True)
    provider_key = Column(String(60), unique=True, nullable=False)
    provider_name = Column(String(120), nullable=False)
    mode = Column(String(30), nullable=False)  # LOCAL_DEMO, PUBLIC_DATA, AUTHORIZED_LIVE
    is_active = Column(Boolean, default=True)
    last_sync_at = Column(DateTime(timezone=True), default=utc_now)
    status = Column(String(30), default="ACTIVE")


class IngestionJob(Base):
    __tablename__ = "ingestion_jobs"
    id = Column(Integer, primary_key=True, index=True)
    job_name = Column(String(100), nullable=False)
    status = Column(String(30), nullable=False)  # COMPLETED, RUNNING, FAILED
    records_processed = Column(Integer, default=0)
    details = Column(Text, default="")
    started_at = Column(DateTime(timezone=True), default=utc_now)
    finished_at = Column(DateTime(timezone=True), nullable=True)


class SystemLog(Base):
    __tablename__ = "system_logs"
    id = Column(Integer, primary_key=True, index=True)
    service_name = Column(String(60), nullable=False)
    level = Column(String(20), default="INFO")
    message = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)
