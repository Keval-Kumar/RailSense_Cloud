export interface DataFreshness {
  source_type: string;
  source_name: string;
  retrieved_at: string;
  journey_date?: string;
  data_status: string;
  freshness_status: string;
}

export interface Station {
  code: string;
  name: string;
  city: string;
  state: string;
  aliases: string;
  zone: string;
  is_major_hub: boolean;
}

export interface ClassAvailability {
  class_code: string;
  class_name: string;
  is_ac: boolean;
  is_reserved: boolean;
  availability_status: string;
  available_count: number | null;
  rac_number: number | null;
  wl_number: number | null;
  passenger_fit_status: string;
  fare_per_passenger: number | null;
  total_fare_for_passengers: number | null;
  is_official_live: boolean;
  quota: string;
  freshness: DataFreshness;
}

export interface CrowdPrediction {
  train_number: string;
  journey_date: string;
  crowd_category: string;
  crowd_index: number | null;
  confidence: number;
  model_name: string;
  contributing_factors: string[];
  explanation: string;
  general_coaches_count: number | null;
  heatmap_label: string;
  freshness: DataFreshness;
}

export interface DelayPrediction {
  train_number: string;
  journey_date: string;
  prob_over_15m: number;
  prob_over_30m: number;
  prob_over_60m: number;
  expected_delay_range: string;
  punctuality_score: number;
  delay_risk: string;
  sample_size: number;
  confidence: number;
  live_running_status: string;
  freshness: DataFreshness;
}

export interface BoardingAlternative {
  station_code: string;
  station_name: string;
  city: string;
  departure_time: string;
  halt_minutes: number;
  distance_from_original_km: number;
  additional_travel_note: string;
  journey_duration_minutes: number;
  suitability_score: number;
  legal_booking_supported: boolean;
  booking_rule_note: string;
  class_availability_summary: Array<{
    class_code: string;
    availability_status: string;
    available_count: number | null;
    passenger_fit_status: string;
    fare_per_passenger: number | null;
  }>;
}

export interface TrainSearchItem {
  train_number: string;
  train_name: string;
  category: string;
  origin_station_code: string;
  destination_station_code: string;
  boarding_station_code: string;
  alighting_station_code: string;
  departure_time: string;
  arrival_time: string;
  duration_minutes: number;
  duration_formatted: string;
  distance_km: number;
  running_days: string;
  runs_on_selected_date: boolean;
  general_coaches_count: number | null;
  classes: ClassAvailability[];
  crowd_prediction: CrowdPrediction;
  delay_prediction: DelayPrediction;
  boarding_alternatives: BoardingAlternative[];
  freshness: DataFreshness;
}

export interface RecommendationCard {
  category: string;
  title: string;
  train_number: string;
  train_name: string;
  recommended_class: string;
  recommended_boarding_station: string;
  score: number;
  explanation: string;
}

export interface RecommendationResponse {
  origin: string;
  destination: string;
  journey_date: string;
  passengers: number;
  date_specific_note: string;
  recommendations: RecommendationCard[];
  trains: TrainSearchItem[];
  coverage_message: string | null;
}

export interface CoachInfo {
  position: number;
  coach_label: string;
  class_code: string;
  capacity: number | null;
  is_verified: boolean;
}

export interface StopInfo {
  station_code: string;
  station_name?: string;
  stop_sequence: number;
  arrival_time: string | null;
  departure_time: string | null;
  halt_minutes: number;
  day_number: number;
  distance_from_origin_km: number;
  platform_number: string | null;
  booking_allowed: boolean;
}

export interface TrainDetail {
  train_number: string;
  train_name: string;
  category: string;
  origin_station_code: string;
  destination_station_code: string;
  running_days: string;
  distance_km: number;
  avg_speed_kmph: number | null;
  general_coaches_count: number | null;
  has_pantry: boolean;
  stops: StopInfo[];
  classes: Array<{
    class_code: string;
    class_name: string;
    is_ac: boolean;
    is_reserved: boolean;
    base_fare_per_km: number;
  }>;
  coaches: CoachInfo[];
  freshness: DataFreshness;
}

export interface TatkalResponse {
  train_number: string;
  train_name: string;
  origin_station: string;
  journey_date: string;
  policy_note: string;
  classes: Array<{
    class_code: string;
    is_ac: boolean;
    tatkal_booking_open_date: string;
    tatkal_booking_open_time: string;
    origin_departure_date: string;
    tatkal_quota_status: string;
    estimated_tatkal_surcharge: number | null;
    official_booking_url: string;
  }>;
  freshness: DataFreshness;
}

export interface CrowdReport {
  id: number;
  train_number: string;
  journey_date: string;
  station_or_segment: string;
  coach_type: string;
  crowd_level: string;
  source_type: string;
  is_flagged: boolean;
  flag_reason?: string | null;
  reported_at: string;
}
