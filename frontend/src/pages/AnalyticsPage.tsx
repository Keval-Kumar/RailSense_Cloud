import React, { useEffect, useState } from 'react';
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, BarChart, Bar, CartesianGrid
} from 'recharts';
import { BarChart3, Send, ShieldAlert } from 'lucide-react';
import { api } from '../services/api';
import { Train3D, type TrainMetricMode } from '../components/Train3D';
import { CoachHeatmap } from '../components/CoachHeatmap';
import { DataFreshnessBadge } from '../components/DataFreshnessBadge';
import { DateInput } from '../components/DateInput';

interface Props {
  reducedMotion: boolean;
  theme?: 'dark' | 'light';
}

export const AnalyticsPage: React.FC<Props> = ({ reducedMotion, theme = 'dark' }) => {
  const [trainNumber, setTrainNumber] = useState('12608');
  const [journeyDate, setJourneyDate] = useState('2026-12-25');
  const [metricMode, setMetricMode] = useState<TrainMetricMode>('crowd');
  const [selectedCoach, setSelectedCoach] = useState<string | null>('GS1');
  const [data, setData] = useState<any>(null);

  // Crowd report form
  const [segment, setSegment] = useState('SBC -> KJM');
  const [crowdLevel, setCrowdLevel] = useState('High');
  const [reportMsg, setReportMsg] = useState<string | null>(null);

  const loadAnalytics = () => {
    api.getAnalyticsOverview(trainNumber, journeyDate).then(setData).catch(() => setData(null));
  };

  useEffect(() => {
    loadAnalytics();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [trainNumber, journeyDate]);

  const handleReportSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await api.submitCrowdReport({
        train_number: trainNumber,
        journey_date: journeyDate,
        station_or_segment: segment,
        coach_type: 'GENERAL',
        crowd_level: crowdLevel,
      });
      setReportMsg(
        res.is_flagged
          ? `Report submitted but flagged: ${res.flag_reason}`
          : 'Passenger crowd report recorded (labelled USER REPORTED).'
      );
      loadAnalytics();
    } catch (err: any) {
      setReportMsg(err.message || 'Failed to submit report.');
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      <div className="glass-card rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-2.5">
          <BarChart3 className="w-6 h-6 text-[#28D7FF]" />
          <div>
            <h1 className="text-xl font-display font-bold text-white">Railway Intelligence Analytics</h1>
            <p className="text-xs text-slate-400">
              3D rake visualization, ML crowd trends, historical delays &amp; passenger reports
            </p>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2.5 text-xs">
          <select
            value={trainNumber}
            onChange={(e) => setTrainNumber(e.target.value)}
            className="bg-[#11152A] border border-slate-700 rounded-xl px-3 py-2 text-white"
          >
            <option value="12608">12608 Lalbagh SF</option>
            <option value="12658">12658 Bengaluru-Chennai Mail</option>
            <option value="12008">12008 Chennai Shatabdi</option>
            <option value="20608">20608 Chennai Vande Bharat</option>
            <option value="12677">12677 Ernakulam Intercity</option>
            <option value="16511">16511 Kannur Express</option>
          </select>
          <DateInput value={journeyDate} onChange={setJourneyDate} />
          {(['crowd', 'class', 'delay'] as const).map((m) => (
            <button
              key={m}
              onClick={() => setMetricMode(m)}
              className={`px-3 py-2 rounded-xl font-mono uppercase ${
                metricMode === m ? 'bg-[#28D7FF] text-[#080A18] font-bold' : 'bg-[#11152A] text-slate-300'
              }`}
            >
              {m}
            </button>
          ))}
        </div>
      </div>

      {data && (
        <>
          <div className="glass-card rounded-2xl p-3">
            <Train3D
              coaches={data.train.coaches}
              selectedCoach={selectedCoach}
              onSelectCoach={setSelectedCoach}
              metricMode={metricMode}
              crowdIndex={data.crowd_prediction.crowd_index}
              reducedMotion={reducedMotion}
              theme={theme}
              heightClass="h-[340px] md:h-[400px]"
            />
          </div>

          <CoachHeatmap
            coaches={data.train.coaches}
            selectedCoach={selectedCoach}
            onSelectCoach={setSelectedCoach}
            crowdCategory={data.crowd_prediction.crowd_category}
            crowdIndex={data.crowd_prediction.crowd_index}
            heatmapLabel={data.crowd_prediction.heatmap_label}
          />

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {/* Crowd Trend Chart */}
            <div className="glass-card rounded-2xl p-5">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-sm font-semibold text-white">Weekly General Crowd Index Trend</h3>
                <DataFreshnessBadge status="SIMULATED DATA" />
              </div>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={data.crowd_trend}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="day" stroke="#94a3b8" fontSize={11} />
                    <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={11} />
                    <Tooltip
                      contentStyle={{ backgroundColor: '#11152A', borderColor: '#28D7FF', fontSize: 12 }}
                    />
                    <Line
                      type="monotone"
                      dataKey="crowd_index"
                      stroke="#FF3D79"
                      strokeWidth={2.5}
                      dot={{ r: 4, fill: '#FF3D79' }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
              <p className="text-xs text-slate-300 mt-2">{data.crowd_prediction.explanation}</p>
            </div>

            {/* Historical Delay Chart */}
            <div className="glass-card rounded-2xl p-5">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-sm font-semibold text-white">Historical Arrival Delays (Minutes)</h3>
                <DataFreshnessBadge status="HISTORICAL DATA" />
              </div>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.delay_history}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="date" stroke="#94a3b8" fontSize={10} />
                    <YAxis stroke="#94a3b8" fontSize={11} />
                    <Tooltip
                      contentStyle={{ backgroundColor: '#11152A', borderColor: '#28D7FF', fontSize: 12 }}
                    />
                    <Bar dataKey="delay_minutes" fill="#28D7FF" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className="text-xs text-slate-300 mt-2 flex flex-wrap gap-4">
                <span>Punctuality: <strong className="text-[#43E39A]">{data.delay_prediction.punctuality_score}/100</strong></span>
                <span>P(&gt;15m): <strong>{Math.round(data.delay_prediction.prob_over_15m * 100)}%</strong></span>
                <span>P(&gt;30m): <strong>{Math.round(data.delay_prediction.prob_over_30m * 100)}%</strong></span>
              </div>
            </div>
          </div>

          {/* ML Model Metrics + Passenger Crowd Reporting */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <div className="glass-card rounded-2xl p-5">
              <h3 className="text-sm font-semibold text-white mb-3">ML Model Evaluation Metrics</h3>
              {data.ml_metrics?.crowd_random_forest ? (
                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div className="bg-[#11152A] border border-slate-800 rounded-xl p-3">
                    <div className="text-slate-400">Crowd Random Forest</div>
                    <div className="text-lg font-mono font-bold text-[#28D7FF]">
                      {(data.ml_metrics.crowd_random_forest.accuracy * 100).toFixed(1)}% Acc
                    </div>
                    <div className="text-[11px] text-slate-400">
                      F1: {data.ml_metrics.crowd_random_forest.f1_weighted} • MAE: {data.ml_metrics.crowd_random_forest.index_mae}
                    </div>
                  </div>
                  <div className="bg-[#11152A] border border-slate-800 rounded-xl p-3">
                    <div className="text-slate-400">Crowd Gradient Boosting</div>
                    <div className="text-lg font-mono font-bold text-[#43E39A]">
                      {(data.ml_metrics.crowd_gradient_boosting.accuracy * 100).toFixed(1)}% Acc
                    </div>
                    <div className="text-[11px] text-slate-400">
                      F1: {data.ml_metrics.crowd_gradient_boosting.f1_weighted}
                    </div>
                  </div>
                </div>
              ) : (
                <p className="text-xs text-slate-400">ML metrics loading...</p>
              )}
            </div>

            <div className="glass-card rounded-2xl p-5">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-sm font-semibold text-white">Voluntary Passenger Crowd Report</h3>
                <DataFreshnessBadge status="USER REPORTED" />
              </div>
              <form onSubmit={handleReportSubmit} className="flex flex-wrap gap-2 text-xs mb-3">
                <input
                  value={segment}
                  onChange={(e) => setSegment(e.target.value)}
                  className="flex-1 min-w-[140px] bg-[#11152A] border border-slate-700 rounded-lg px-2.5 py-1.5 text-white"
                  placeholder="Segment e.g. SBC -> KJM"
                />
                <select
                  value={crowdLevel}
                  onChange={(e) => setCrowdLevel(e.target.value)}
                  className="bg-[#11152A] border border-slate-700 rounded-lg px-2.5 py-1.5 text-white"
                >
                  <option value="Low">Low</option>
                  <option value="Moderate">Moderate</option>
                  <option value="High">High</option>
                  <option value="Very High">Very High</option>
                </select>
                <button
                  type="submit"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#FF3D79] text-white font-semibold"
                >
                  <Send className="w-3.5 h-3.5" /> Submit
                </button>
              </form>
              {reportMsg && <p className="text-xs text-[#28D7FF] mb-2">{reportMsg}</p>}
              <div className="space-y-1.5 max-h-32 overflow-y-auto">
                {data.reports.map((r: any) => (
                  <div
                    key={r.id}
                    className="flex items-center justify-between text-[11px] bg-[#11152A] px-2.5 py-1.5 rounded-lg"
                  >
                    <span className="text-slate-200">
                      {r.station_or_segment} • <strong>{r.crowd_level}</strong>
                    </span>
                    <span className="flex items-center gap-1.5 text-slate-400 font-mono">
                      {r.is_flagged && <ShieldAlert className="w-3.5 h-3.5 text-[#FFB547]" />}
                      {r.source_type}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
};
