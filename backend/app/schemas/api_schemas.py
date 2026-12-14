"""Pydantic schemas for RailSense Cloud REST APIs."""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class DataFreshness(BaseModel):
    source_type: str  # LIVE DATA | HISTORICAL DATA | SIMULATED DATA | USER REPORTED | UNAVAILABLE | DEMO DATA
    source_name: str
    retrieved_at: datetime
    journey_date: Optional[str] = None
    data_status: str
    freshness_status: str


class StationOut(BaseModel):
    code: str
    name: str
    city: str
    state: str
    aliases: str
    zone: str
    is_major_hub: bool


class StopOut(BaseModel):
    station_code: str
    station_name: Optional[str] = None
    stop_sequence: int
    arrival_time: Optional[str]
    departure_time: Optional[str]
    halt_minutes: int
    day_number: int
    distance_from_origin_km: float
    platform_number: Optional[str]
    booking_allowed: bool


class ClassAvailabilityOut(BaseModel):
    class_code: str
    class_name: str
    is_ac: bool
    is_reserved: bool
    availability_status: str  # AVAILABLE, RAC, WL, UNAVAILABLE, UNRESERVED
    available_count: Optional[int] = None
    rac_number: Optional[int] = None
    wl_number: Optional[int] = None
    passenger_fit_status: str  # ALL_CONFIRMED, PARTIAL_CONFIRMED, RAC_OR_WL, UNAVAILABLE, UNRESERVED
    fare_per_passenger: Optional[float] = None
    total_fare_for_passengers: Optional[float] = None
    is_official_live: bool = False
    quota: str = "GN"
    freshness: DataFreshness


class CoachOut(BaseModel):
    position: int
    coach_label: str
    class_code: str
    capacity: Optional[int]
    is_verified: bool


class CrowdPredictionRequest(BaseModel):
    train_number: str
    journey_date: str
    departure_hour: Optional[int] = None
    route_popularity: Optional[float] = None


class CrowdPredictionResponse(BaseModel):
    train_number: str
    journey_date: str
    crowd_category: str  # Low | Moderate | High | Very High | Insufficient data
    crowd_index: Optional[float] = None
    confidence: float
    model_name: str
    contributing_factors: List[str]
    explanation: str
    general_coaches_count: Optional[int] = None
    heatmap_label: str
    freshness: DataFreshness


class DelayPredictionRequest(BaseModel):
    train_number: str
    journey_date: str


class DelayPredictionResponse(BaseModel):
    train_number: str
    journey_date: str
    prob_over_15m: float
    prob_over_30m: float
    prob_over_60m: float
    expected_delay_range: str
    punctuality_score: float
    delay_risk: str  # Low | Moderate | High | Insufficient data
    sample_size: int
    confidence: float
    live_running_status: str
    freshness: DataFreshness


class WaitlistPredictionRequest(BaseModel):
    train_number: str
    class_code: str
    journey_date: str
    days_before_departure: int = Field(ge=0, le=120)
    initial_wl: int = Field(ge=1, le=500)


class WaitlistPredictionResponse(BaseModel):
    train_number: str
    class_code: str
    journey_date: str
    confirmation_probability: Optional[float] = None
    confidence: Optional[float] = None
    historical_sample_size: int
    contributing_factors: List[str]
    status_message: str
    freshness: DataFreshness


class TatkalClassInfo(BaseModel):
    class_code: str
    is_ac: bool
    tatkal_booking_open_date: str
    tatkal_booking_open_time: str
    origin_departure_date: str
    tatkal_quota_status: str
    estimated_tatkal_surcharge: Optional[float] = None
    official_booking_url: str = "https://www.irctc.co.in/nget/train-search"


class TatkalResponse(BaseModel):
    train_number: str
    train_name: str
    origin_station: str
    journey_date: str
    policy_note: str
    classes: List[TatkalClassInfo]
    freshness: DataFreshness


class BoardingAlternativeOut(BaseModel):
    station_code: str
    station_name: str
    city: str
    departure_time: str
    halt_minutes: int
    distance_from_original_km: float
    additional_travel_note: str
    journey_duration_minutes: int
    suitability_score: float
    legal_booking_supported: bool
    booking_rule_note: str
    class_availability_summary: List[Dict[str, Any]]


class TrainSearchItem(BaseModel):
    train_number: str
    train_name: str
    category: str
    origin_station_code: str
    destination_station_code: str
    boarding_station_code: str
    alighting_station_code: str
    departure_time: str
    arrival_time: str
    duration_minutes: int
    duration_formatted: str
    distance_km: float
    running_days: str
    runs_on_selected_date: bool
    general_coaches_count: Optional[int]
    classes: List[ClassAvailabilityOut]
    crowd_prediction: CrowdPredictionResponse
    delay_prediction: DelayPredictionResponse
    boarding_alternatives: List[BoardingAlternativeOut] = []
    freshness: DataFreshness


class RecommendationCard(BaseModel):
    category: str  # BEST_OVERALL | BEST_SEAT_CHANCE | BEST_BUDGET | FASTEST | LEAST_CROWDED | MOST_RELIABLE
    title: str
    train_number: str
    train_name: str
    recommended_class: str
    recommended_boarding_station: str
    score: float
    explanation: str


class RecommendationRequest(BaseModel):
    origin: str
    destination: str
    journey_date: str
    passengers: int = Field(default=1, ge=1, le=6)
    preferred_class: str = "ALL"
    preferred_time: str = "ANY"  # ANY | MORNING | AFTERNOON | EVENING | NIGHT
    preference: str = "best_overall"  # best_overall | cheapest | fastest | least_crowded | most_reliable


class RecommendationResponse(BaseModel):
    origin: str
    destination: str
    journey_date: str
    passengers: int
    date_specific_note: str
    recommendations: List[RecommendationCard]
    trains: List[TrainSearchItem]
    coverage_message: Optional[str] = None


class CrowdReportCreate(BaseModel):
    train_number: str
    journey_date: str
    station_or_segment: str
    coach_type: str = "GENERAL"
    crowd_level: str  # Low | Moderate | High | Very High


class CrowdReportOut(BaseModel):
    id: int
    train_number: str
    journey_date: str
    station_or_segment: str
    coach_type: str
    crowd_level: str
    source_type: str
    is_flagged: bool
    flag_reason: Optional[str]
    reported_at: datetime
