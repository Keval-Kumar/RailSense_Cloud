import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  ArrowLeftRight, Search, Award, Armchair, Wallet, Zap, Users, Clock,
  MapPin, ExternalLink, AlertTriangle, CheckCircle2
} from 'lucide-react';
import { api } from '../services/api';
import type {
  Station, RecommendationResponse, TrainSearchItem, TatkalResponse
} from '../types';
import { DataFreshnessBadge } from '../components/DataFreshnessBadge';
import { ComparisonTable } from '../components/ComparisonTable';
import { DateInput } from '../components/DateInput';

export const PlanJourneyPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [origin, setOrigin] = useState(searchParams.get('origin') || 'Bengaluru');
  const [destination, setDestination] = useState(searchParams.get('destination') || 'Chennai');
  const [journeyDate, setJourneyDate] = useState(searchParams.get('date') || '2026-12-25');
  const [passengers, setPassengers] = useState(Number(searchParams.get('passengers')) || 3);
  const [preferredClass, setPreferredClass] = useState('ALL');
  const [preferredTime, setPreferredTime] = useState('ANY');
  const [preference, setPreference] = useState('best_overall');

  const [originSuggestions, setOriginSuggestions] = useState<Station[]>([]);
  const [destSuggestions, setDestSuggestions] = useState<Station[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<RecommendationResponse | null>(null);
  const [selectedTrain, setSelectedTrain] = useState<TrainSearchItem | null>(null);
  const [tatkalInfo, setTatkalInfo] = useState<TatkalResponse | null>(null);

  // Waitlist calculator state
  const [wlNumber, setWlNumber] = useState(18);
  const [wlClass, setWlClass] = useState('SL');
  const [wlResult, setWlResult] = useState<string | null>(null);

  const runSearch = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!journeyDate) {
      setError('Please select a valid journey date.');
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const data = await api.getRecommendations({
        origin,
        destination,
        journey_date: journeyDate,
        passengers,
        preferred_class: preferredClass,
        preferred_time: preferredTime,
        preference,
      });
      setResult(data);
      const firstTrain = data.trains[0] || null;
      setSelectedTrain(firstTrain);
      if (firstTrain) {
        api.getTatkal(firstTrain.train_number, journeyDate, firstTrain.boarding_station_code)
          .then(setTatkalInfo)
          .catch(() => setTatkalInfo(null));
      } else {
        setTatkalInfo(null);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to fetch journey recommendations.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runSearch();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSelectTrain = async (train: TrainSearchItem) => {
    setSelectedTrain(train);
    setWlResult(null);
    try {
      const t = await api.getTatkal(train.train_number, journeyDate, train.boarding_station_code);
      setTatkalInfo(t);
    } catch {
      setTatkalInfo(null);
    }
  };

  const handleOriginChange = async (val: string) => {
    setOrigin(val);
    if (val.length >= 2) {
      const res = await api.searchStations(val).catch(() => ({ stations: [] }));
      setOriginSuggestions(res.stations.slice(0, 5));
    } else {
      setOriginSuggestions([]);
    }
  };

  const handleDestChange = async (val: string) => {
    setDestination(val);
    if (val.length >= 2) {
      const res = await api.searchStations(val).catch(() => ({ stations: [] }));
      setDestSuggestions(res.stations.slice(0, 5));
    } else {
      setDestSuggestions([]);
    }
  };

  const swapStations = () => {
    setOrigin(destination);
    setDestination(origin);
    setOriginSuggestions([]);
    setDestSuggestions([]);
  };

  const checkWaitlist = async () => {
    if (!selectedTrain) return;
    try {
      const res = await api.predictWaitlist({
        train_number: selectedTrain.train_number,
        class_code: wlClass,
        journey_date: journeyDate,
        days_before_departure: 10,
        initial_wl: wlNumber,
      });
      setWlResult(res.status_message);
    } catch {
      setWlResult('Waitlist prediction unavailable.');
    }
  };

  const iconForCategory = (cat: string) => {
    if (cat === 'BEST_OVERALL') return <Award className="w-5 h-5 text-[#28D7FF]" />;
    if (cat === 'BEST_SEAT_CHANCE') return <Armchair className="w-5 h-5 text-[#43E39A]" />;
    if (cat === 'BEST_BUDGET') return <Wallet className="w-5 h-5 text-[#FFB547]" />;
    if (cat === 'FASTEST') return <Zap className="w-5 h-5 text-[#28D7FF]" />;
    if (cat === 'LEAST_CROWDED') return <Users className="w-5 h-5 text-[#43E39A]" />;
    return <Clock className="w-5 h-5 text-[#FF3D79]" />;
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      {/* Search Form */}
      <form onSubmit={runSearch} className="glass-card rounded-2xl p-5">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
          <h1 className="text-xl font-display font-bold text-white">Plan Your Railway Journey</h1>
          <span className="text-xs text-slate-400">
            Train running days &amp; seat availability are date-specific.
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-12 gap-3 items-end">
          <div className="md:col-span-3 relative">
            <label className="block text-[11px] text-slate-400 mb-1">From (City / Station)</label>
            <input
              value={origin}
              onChange={(e) => handleOriginChange(e.target.value)}
              className="w-full bg-[#11152A] border border-slate-700 rounded-xl px-3 py-2 text-sm text-white"
              placeholder="Bengaluru / SBC"
            />
            {originSuggestions.length > 0 && (
              <div className="absolute z-30 left-0 right-0 mt-1 bg-[#11152A] border border-slate-700 rounded-xl overflow-hidden shadow-xl">
                {originSuggestions.map((s) => (
                  <button
                    type="button"
                    key={s.code}
                    onClick={() => {
                      setOrigin(s.code);
                      setOriginSuggestions([]);
                    }}
                    className="w-full text-left px-3 py-2 text-xs hover:bg-[#28D7FF]/15 text-slate-200 flex justify-between"
                  >
                    <span>{s.name} ({s.city})</span>
                    <span className="font-mono text-[#28D7FF]">{s.code}</span>
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className="md:col-span-1 flex justify-center">
            <button
              type="button"
              onClick={swapStations}
              className="p-2.5 rounded-xl bg-[#11152A] border border-slate-700 text-[#28D7FF] hover:border-[#28D7FF]"
              aria-label="Swap departure and destination"
            >
              <ArrowLeftRight className="w-4 h-4" />
            </button>
          </div>

          <div className="md:col-span-3 relative">
            <label className="block text-[11px] text-slate-400 mb-1">To (City / Station)</label>
            <input
              value={destination}
              onChange={(e) => handleDestChange(e.target.value)}
              className="w-full bg-[#11152A] border border-slate-700 rounded-xl px-3 py-2 text-sm text-white"
              placeholder="Chennai / MAS"
            />
            {destSuggestions.length > 0 && (
              <div className="absolute z-30 left-0 right-0 mt-1 bg-[#11152A] border border-slate-700 rounded-xl overflow-hidden shadow-xl">
                {destSuggestions.map((s) => (
                  <button
                    type="button"
                    key={s.code}
                    onClick={() => {
                      setDestination(s.code);
                      setDestSuggestions([]);
                    }}
                    className="w-full text-left px-3 py-2 text-xs hover:bg-[#28D7FF]/15 text-slate-200 flex justify-between"
                  >
                    <span>{s.name} ({s.city})</span>
                    <span className="font-mono text-[#28D7FF]">{s.code}</span>
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className="md:col-span-2">
            <label className="block text-[11px] text-slate-400 mb-1">Journey Date</label>
            <DateInput value={journeyDate} onChange={setJourneyDate} />
          </div>

          <div className="md:col-span-1">
            <label className="block text-[11px] text-slate-400 mb-1">Pax</label>
            <select
              value={passengers}
              onChange={(e) => setPassengers(Number(e.target.value))}
              className="w-full bg-[#11152A] border border-slate-700 rounded-xl px-2 py-2 text-sm text-white"
            >
              {[1, 2, 3, 4, 5, 6].map((n) => (
                <option key={n} value={n}>{n}</option>
              ))}
            </select>
          </div>

          <div className="md:col-span-2">
            <button
              type="submit"
              disabled={loading}
              className="w-full flex items-center justify-center gap-2 bg-[#28D7FF] text-[#080A18] font-bold rounded-xl px-4 py-2 text-sm hover:opacity-95 transition"
            >
              <Search className="w-4 h-4" />
              <span>{loading ? 'Analyzing...' : 'Search'}</span>
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mt-3 pt-3 border-t border-slate-800/80 text-xs">
          <div>
            <label className="block text-slate-400 mb-1">Preferred Class</label>
            <select
              value={preferredClass}
              onChange={(e) => setPreferredClass(e.target.value)}
              className="w-full bg-[#11152A] border border-slate-700 rounded-lg px-2.5 py-1.5 text-slate-200"
            >
              <option value="ALL">All Classes</option>
              <option value="SL">Sleeper (SL)</option>
              <option value="3A">AC 3 Tier (3A)</option>
              <option value="2A">AC 2 Tier (2A)</option>
              <option value="CC">AC Chair Car (CC)</option>
              <option value="2S">Second Sitting (2S)</option>
              <option value="GN">General (GN)</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-400 mb-1">Preferred Departure Time</label>
            <select
              value={preferredTime}
              onChange={(e) => setPreferredTime(e.target.value)}
              className="w-full bg-[#11152A] border border-slate-700 rounded-lg px-2.5 py-1.5 text-slate-200"
            >
              <option value="ANY">Any Time</option>
              <option value="MORNING">Morning (05:00 - 12:00)</option>
              <option value="AFTERNOON">Afternoon (12:00 - 17:00)</option>
              <option value="EVENING">Evening (17:00 - 21:00)</option>
              <option value="NIGHT">Night (21:00 - 05:00)</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-400 mb-1">Travel Priority</label>
            <select
              value={preference}
              onChange={(e) => setPreference(e.target.value)}
              className="w-full bg-[#11152A] border border-slate-700 rounded-lg px-2.5 py-1.5 text-slate-200"
            >
              <option value="best_overall">Best Overall Journey</option>
              <option value="cheapest">Cheapest Fare</option>
              <option value="fastest">Fastest Duration</option>
              <option value="least_crowded">Least Crowded</option>
              <option value="most_reliable">Most Reliable Historically</option>
            </select>
          </div>
        </div>
      </form>

      {error && (
        <div className="rounded-xl bg-[#FF3D79]/15 border border-[#FF3D79]/40 p-4 text-sm text-[#FF3D79]">
          {error}
        </div>
      )}

      {result?.coverage_message && (
        <div className="glass-card rounded-2xl p-6 text-center text-slate-300">
          <AlertTriangle className="w-8 h-8 text-[#FFB547] mx-auto mb-2" />
          <p className="text-sm">{result.coverage_message}</p>
          <p className="text-xs text-slate-400 mt-1">
            Supported demo corridors include Bengaluru–Chennai, Bengaluru–Coimbatore, Mysuru–Mangaluru, and Mysuru–Coimbatore.
          </p>
        </div>
      )}

      {result && result.recommendations.length > 0 && (
        <>
          {/* Recommendation Cards */}
          <div>
            <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
              <h2 className="text-lg font-display font-bold text-white">
                Intelligent Recommendations ({result.origin} → {result.destination}, {result.passengers} Pax)
              </h2>
              <DataFreshnessBadge status="DEMO DATA" label="CURATED + SIMULATED SNAPSHOT" />
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {result.recommendations.slice(0, 3).map((rec) => (
                <div key={rec.category} className="glass-card rounded-2xl p-4 border-t-2 border-t-[#28D7FF]">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      {iconForCategory(rec.category)}
                      <span className="text-xs font-mono uppercase text-[#28D7FF]">{rec.title}</span>
                    </div>
                    <span className="text-xs font-mono text-slate-400">{rec.recommended_class}</span>
                  </div>
                  <div className="text-base font-bold text-white">
                    {rec.train_name} <span className="text-xs font-mono text-slate-400">#{rec.train_number}</span>
                  </div>
                  <p className="text-xs text-slate-300 mt-2 leading-relaxed">{rec.explanation}</p>
                </div>
              ))}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-3">
              {result.recommendations.slice(3).map((rec) => (
                <div key={rec.category} className="glass-card rounded-xl p-3.5 flex items-start gap-3">
                  {iconForCategory(rec.category)}
                  <div>
                    <div className="text-[11px] font-mono uppercase text-slate-400">{rec.title}</div>
                    <div className="text-sm font-semibold text-white">
                      {rec.train_name} (#{rec.train_number})
                    </div>
                    <p className="text-xs text-slate-300 mt-1">{rec.explanation}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Comparison Table */}
          <ComparisonTable
            trains={result.trains}
            passengers={passengers}
            onSelectTrain={handleSelectTrain}
            selectedTrainNumber={selectedTrain?.train_number}
          />

          {/* Selected Train Deep-Dive */}
          {selectedTrain && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              {/* Availability & Waitlist */}
              <div className="glass-card rounded-2xl p-5 space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-base font-bold text-white">
                      {selectedTrain.train_name} (#{selectedTrain.train_number})
                    </h3>
                    <p className="text-xs text-slate-400">
                      Reserved Availability &amp; Fare for {passengers} Passenger(s)
                    </p>
                  </div>
                  <DataFreshnessBadge status="SIMULATED DATA" />
                </div>

                <div className="space-y-2">
                  {selectedTrain.classes.map((cls) => (
                    <div
                      key={cls.class_code}
                      className="flex flex-wrap items-center justify-between gap-2 bg-[#11152A] border border-slate-800 rounded-xl px-3.5 py-2.5 text-xs"
                    >
                      <div>
                        <span className="font-mono font-bold text-white mr-2">{cls.class_code}</span>
                        <span className="text-slate-300">{cls.class_name}</span>
                      </div>
                      <div className="flex items-center gap-3">
                        <span
                          className={`font-mono font-semibold ${
                            cls.passenger_fit_status === 'ALL_CONFIRMED'
                              ? 'text-[#43E39A]'
                              : cls.passenger_fit_status === 'PARTIAL_CONFIRMED'
                              ? 'text-[#FFB547]'
                              : 'text-[#FF3D79]'
                          }`}
                        >
                          {cls.availability_status}
                          {cls.available_count !== null ? ` (${cls.available_count})` : ''}
                          {cls.rac_number !== null ? ` ${cls.rac_number}` : ''}
                          {cls.wl_number !== null ? ` ${cls.wl_number}` : ''}
                        </span>
                        <span className="text-slate-400">
                          {cls.passenger_fit_status === 'ALL_CONFIRMED' && (
                            <span className="inline-flex items-center gap-1 text-[#43E39A]">
                              <CheckCircle2 className="w-3.5 h-3.5" /> All {passengers} fit
                            </span>
                          )}
                          {cls.passenger_fit_status === 'PARTIAL_CONFIRMED' && `Partial fit (${cls.available_count}/${passengers})`}
                        </span>
                        <span className="font-mono text-white">
                          {cls.total_fare_for_passengers !== null ? `₹${cls.total_fare_for_passengers}` : '—'}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>

                {/* Waitlist Confirmation Prediction */}
                <div className="rounded-xl bg-[#11152A]/90 border border-slate-800 p-3.5">
                  <div className="text-xs font-semibold text-[#28D7FF] mb-2">
                    Waitlist Confirmation Probability (ML Model)
                  </div>
                  <div className="flex flex-wrap items-center gap-2 text-xs">
                    <select
                      value={wlClass}
                      onChange={(e) => setWlClass(e.target.value)}
                      className="bg-[#080A18] border border-slate-700 rounded-lg px-2 py-1 text-white"
                    >
                      <option value="SL">SL</option>
                      <option value="3A">3A</option>
                      <option value="2A">2A</option>
                    </select>
                    <input
                      type="number"
                      min={1}
                      max={200}
                      value={wlNumber}
                      onChange={(e) => setWlNumber(Number(e.target.value))}
                      className="w-20 bg-[#080A18] border border-slate-700 rounded-lg px-2 py-1 text-white"
                      placeholder="WL #"
                    />
                    <button
                      type="button"
                      onClick={checkWaitlist}
                      className="px-3 py-1 rounded-lg bg-[#28D7FF]/20 text-[#28D7FF] border border-[#28D7FF]/40 hover:bg-[#28D7FF] hover:text-[#080A18] font-medium"
                    >
                      Estimate Confirmation
                    </button>
                  </div>
                  {wlResult && <p className="text-xs text-slate-300 mt-2">{wlResult}</p>}
                </div>
              </div>

              {/* Boarding Station Intelligence & Tatkal */}
              <div className="space-y-5">
                <div className="glass-card rounded-2xl p-5">
                  <div className="flex items-center gap-2 mb-3">
                    <MapPin className="w-4 h-4 text-[#28D7FF]" />
                    <h3 className="text-base font-bold text-white">Smart Boarding Station Intelligence</h3>
                  </div>
                  {selectedTrain.boarding_alternatives.length === 0 ? (
                    <p className="text-xs text-slate-400">
                      No intermediate metro boarding alternatives within 90 km for this train.
                    </p>
                  ) : (
                    <div className="space-y-2.5">
                      {selectedTrain.boarding_alternatives.map((alt) => (
                        <div
                          key={alt.station_code}
                          className="bg-[#11152A] border border-slate-800 rounded-xl p-3 text-xs"
                        >
                          <div className="flex items-center justify-between mb-1">
                            <span className="font-semibold text-white">
                              {alt.station_name} ({alt.station_code})
                            </span>
                            <span className="font-mono text-[#43E39A]">
                              Suitability {alt.suitability_score}/100
                            </span>
                          </div>
                          <div className="text-slate-400 mb-1.5">
                            Dep {alt.departure_time} • Halt {alt.halt_minutes}m • {alt.additional_travel_note}
                          </div>
                          <div className="flex flex-wrap gap-2 mb-1.5">
                            {alt.class_availability_summary.map((cs) => (
                              <span
                                key={cs.class_code}
                                className="px-2 py-0.5 rounded bg-slate-800 font-mono text-[11px] text-slate-200"
                              >
                                {cs.class_code}: {cs.availability_status}
                                {cs.available_count !== null ? ` (${cs.available_count})` : ''}
                              </span>
                            ))}
                          </div>
                          <p className="text-[11px] text-slate-400">{alt.booking_rule_note}</p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {/* Tatkal Guidance */}
                {tatkalInfo && (
                  <div className="glass-card rounded-2xl p-5">
                    <div className="flex items-center justify-between mb-2">
                      <h3 className="text-base font-bold text-white">Tatkal Booking Guidance</h3>
                      <a
                        href="https://www.irctc.co.in/nget/train-search"
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-xs text-[#28D7FF] hover:underline"
                      >
                        Official IRCTC <ExternalLink className="w-3 h-3" />
                      </a>
                    </div>
                    <p className="text-[11px] text-slate-300 mb-3">{tatkalInfo.policy_note}</p>
                    <div className="grid grid-cols-2 gap-2 text-xs">
                      {tatkalInfo.classes.slice(0, 4).map((tc) => (
                        <div key={tc.class_code} className="bg-[#11152A] border border-slate-800 rounded-lg p-2.5">
                          <div className="font-mono font-bold text-white">{tc.class_code}</div>
                          <div className="text-slate-300">
                            Opens: {tc.tatkal_booking_open_date} at {tc.tatkal_booking_open_time}
                          </div>
                          <div className="text-[10px] text-slate-400">
                            Origin dep: {tc.origin_departure_date}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
};
