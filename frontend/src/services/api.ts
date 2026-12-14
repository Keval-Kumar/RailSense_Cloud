import type {
  Station,
  RecommendationResponse,
  TrainDetail,
  TatkalResponse,
  CrowdReport,
} from '../types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  searchStations: (q: string) =>
    request<{ stations: Station[] }>(`/api/v1/stations/search?q=${encodeURIComponent(q)}`),

  getRecommendations: (payload: {
    origin: string;
    destination: string;
    journey_date: string;
    passengers: number;
    preferred_class: string;
    preferred_time: string;
    preference: string;
  }) =>
    request<RecommendationResponse>('/api/v1/recommendations', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  getTrainDetail: (trainNumber: string) =>
    request<TrainDetail>(`/api/v1/trains/${encodeURIComponent(trainNumber)}`),

  getTatkal: (trainNumber: string, journeyDate: string, boardingCode?: string) =>
    request<TatkalResponse>(
      `/api/v1/tatkal?train_number=${encodeURIComponent(trainNumber)}&journey_date=${encodeURIComponent(journeyDate)}${
        boardingCode ? `&boarding_code=${encodeURIComponent(boardingCode)}` : ''
      }`
    ),

  predictWaitlist: (payload: {
    train_number: string;
    class_code: string;
    journey_date: string;
    days_before_departure: number;
    initial_wl: number;
  }) =>
    request<{
      confirmation_probability: number | null;
      confidence: number | null;
      historical_sample_size: number;
      contributing_factors: string[];
      status_message: string;
    }>('/api/v1/predictions/waitlist', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  getAnalyticsOverview: (trainNumber: string, journeyDate: string) =>
    request<any>(
      `/api/v1/analytics/overview?train_number=${encodeURIComponent(trainNumber)}&journey_date=${encodeURIComponent(journeyDate)}`
    ),

  submitCrowdReport: (payload: {
    train_number: string;
    journey_date: string;
    station_or_segment: string;
    coach_type: string;
    crowd_level: string;
  }) =>
    request<CrowdReport>('/api/v1/crowd-reports', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  getCloudHealth: () => request<any>('/api/v1/cloud/health'),
};
