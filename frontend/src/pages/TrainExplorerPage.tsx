import React, { useEffect, useState } from 'react';
import { Compass, Clock, MapPin } from 'lucide-react';
import { api } from '../services/api';
import type { TrainDetail } from '../types';
import { DataFreshnessBadge } from '../components/DataFreshnessBadge';

const DEMO_TRAINS = [
  { num: '12608', label: '12608 — Lalbagh SF Express (SBC → MAS)' },
  { num: '12008', label: '12008 — Chennai Shatabdi (MYS → MAS)' },
  { num: '20608', label: '20608 — Chennai Vande Bharat (MYS → MAS)' },
  { num: '12658', label: '12658 — Bengaluru Chennai Mail (SBC → MAS)' },
  { num: '12640', label: '12640 — Brindavan SF Express (SBC → MAS)' },
  { num: '16022', label: '16022 — Kaveri Express (MYS → MAS)' },
  { num: '12677', label: '12677 — Ernakulam Intercity (SBC → CBE)' },
  { num: '16526', label: '16526 — Kanyakumari Express (SBC → CBE)' },
  { num: '20641', label: '20641 — Coimbatore UDAY Express (SBC → CBE)' },
  { num: '16511', label: '16511 — Kannur Express (SBC → MAQ)' },
  { num: '16585', label: '16585 — Murdeshwar Express (SMVB → MAQ)' },
  { num: '16232', label: '16232 — Mayiladuthurai Express (MYS → CBE)' },
];

export const TrainExplorerPage: React.FC = () => {
  const [selectedNum, setSelectedNum] = useState('12608');
  const [detail, setDetail] = useState<TrainDetail | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    api
      .getTrainDetail(selectedNum)
      .then(setDetail)
      .finally(() => setLoading(false));
  }, [selectedNum]);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      <div className="glass-card rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-2.5">
          <Compass className="w-6 h-6 text-[#28D7FF]" />
          <div>
            <h1 className="text-xl font-display font-bold text-white">Train Explorer</h1>
            <p className="text-xs text-slate-400">
              Inspect verified schedule stops, coach composition, and classes
            </p>
          </div>
        </div>
        <select
          value={selectedNum}
          onChange={(e) => setSelectedNum(e.target.value)}
          className="bg-[#11152A] border border-slate-700 rounded-xl px-3.5 py-2 text-sm text-white"
        >
          {DEMO_TRAINS.map((t) => (
            <option key={t.num} value={t.num}>
              {t.label}
            </option>
          ))}
        </select>
      </div>

      {loading || !detail ? (
        <div className="glass-card rounded-2xl p-8 text-center text-slate-400 text-sm">
          Loading train details...
        </div>
      ) : (
        <>
          <div className="glass-card rounded-2xl p-5">
            <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
              <div>
                <h2 className="text-lg font-bold text-white">
                  {detail.train_name} (#{detail.train_number})
                </h2>
                <p className="text-xs text-slate-400">
                  {detail.category} • {detail.origin_station_code} → {detail.destination_station_code} •{' '}
                  {detail.distance_km} km • Runs: {detail.running_days}
                </p>
              </div>
              <DataFreshnessBadge status={detail.freshness.data_status} />
            </div>

            <div className="mb-4 rounded-xl bg-[#11152A] border border-slate-800 px-3.5 py-2.5 text-xs text-slate-300 flex items-center justify-between">
              <span>Live Running Status:</span>
              <span className="font-mono text-slate-400">
                Live running status unavailable (Local Demo Mode)
              </span>
            </div>

            <h3 className="text-sm font-semibold text-white mb-2">Coach Composition</h3>
            <div className="flex flex-wrap gap-1.5 mb-6">
              {detail.coaches.map((c) => (
                <div
                  key={c.position}
                  className="px-2.5 py-1.5 rounded-lg bg-[#11152A] border border-slate-700 text-center"
                >
                  <div className="font-mono text-xs font-bold text-[#28D7FF]">{c.coach_label}</div>
                  <div className="text-[10px] text-slate-400">{c.class_code}</div>
                </div>
              ))}
            </div>

            <h3 className="text-sm font-semibold text-white mb-2 flex items-center gap-1.5">
              <MapPin className="w-4 h-4 text-[#28D7FF]" />
              Scheduled Route Stops ({detail.stops.length})
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 font-mono">
                    <th className="py-2 pr-3">#</th>
                    <th className="py-2 px-2">Station</th>
                    <th className="py-2 px-2">Arr</th>
                    <th className="py-2 px-2">Dep</th>
                    <th className="py-2 px-2">Halt</th>
                    <th className="py-2 px-2">Day</th>
                    <th className="py-2 px-2">Distance</th>
                    <th className="py-2 pl-2">Platform</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70">
                  {detail.stops.map((st) => (
                    <tr key={st.stop_sequence} className="hover:bg-[#11152A]/60">
                      <td className="py-2 pr-3 font-mono text-slate-400">{st.stop_sequence}</td>
                      <td className="py-2 px-2 font-medium text-white">
                        {st.station_name} <span className="font-mono text-[#28D7FF]">({st.station_code})</span>
                      </td>
                      <td className="py-2 px-2 font-mono text-slate-300">{st.arrival_time}</td>
                      <td className="py-2 px-2 font-mono text-slate-300">{st.departure_time}</td>
                      <td className="py-2 px-2 text-slate-400">
                        <span className="inline-flex items-center gap-1">
                          <Clock className="w-3 h-3" /> {st.halt_minutes}m
                        </span>
                      </td>
                      <td className="py-2 px-2 font-mono text-slate-300">Day {st.day_number}</td>
                      <td className="py-2 px-2 font-mono text-slate-300">{st.distance_from_origin_km} km</td>
                      <td className="py-2 pl-2 font-mono text-slate-400">PF {st.platform_number || '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
};
