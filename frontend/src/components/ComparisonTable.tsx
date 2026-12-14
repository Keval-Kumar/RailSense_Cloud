import React, { useState } from 'react';
import { Filter } from 'lucide-react';
import type { TrainSearchItem, ClassAvailability } from '../types';

interface Props {
  trains: TrainSearchItem[];
  passengers: number;
  onSelectTrain: (train: TrainSearchItem) => void;
  selectedTrainNumber?: string;
}

function formatClassCell(cls?: ClassAvailability) {
  if (!cls) return <span className="text-slate-600">—</span>;
  if (cls.availability_status === 'AVAILABLE') {
    return (
      <span className="text-[#43E39A] font-mono text-xs">
        AVL {cls.available_count}
        {cls.passenger_fit_status === 'PARTIAL_CONFIRMED' && (
          <span className="block text-[10px] text-[#FFB547]">Partial</span>
        )}
      </span>
    );
  }
  if (cls.availability_status === 'RAC') {
    return <span className="text-[#FFB547] font-mono text-xs">RAC {cls.rac_number}</span>;
  }
  if (cls.availability_status === 'WL') {
    return <span className="text-[#FF3D79] font-mono text-xs">WL {cls.wl_number}</span>;
  }
  return <span className="text-slate-400 font-mono text-xs">{cls.availability_status}</span>;
}

export const ComparisonTable: React.FC<Props> = ({
  trains,
  passengers,
  onSelectTrain,
  selectedTrainNumber,
}) => {
  const [crowdFilter, setCrowdFilter] = useState<string>('ALL');
  const [availOnly, setAvailOnly] = useState<boolean>(false);
  const [maxDurationHrs, setMaxDurationHrs] = useState<number>(20);

  const filtered = trains.filter((t) => {
    if (crowdFilter !== 'ALL' && t.crowd_prediction.crowd_category !== crowdFilter) return false;
    if (availOnly && !t.classes.some((c) => c.passenger_fit_status === 'ALL_CONFIRMED')) return false;
    if (t.duration_minutes > maxDurationHrs * 60) return false;
    return true;
  });

  return (
    <div className="glass-card rounded-2xl p-5">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-[#28D7FF]" />
          <h3 className="text-base font-semibold text-white">
            Side-by-Side Train Comparison ({filtered.length} trains)
          </h3>
        </div>
        <div className="flex flex-wrap items-center gap-3 text-xs">
          <select
            value={crowdFilter}
            onChange={(e) => setCrowdFilter(e.target.value)}
            className="bg-[#11152A] border border-slate-700 rounded-lg px-2.5 py-1.5 text-slate-200"
            aria-label="Filter by crowd level"
          >
            <option value="ALL">All Crowd Levels</option>
            <option value="Low">Low Crowd</option>
            <option value="Moderate">Moderate Crowd</option>
            <option value="High">High Crowd</option>
            <option value="Very High">Very High Crowd</option>
          </select>
          <label className="flex items-center gap-1.5 text-slate-300 cursor-pointer">
            <input
              type="checkbox"
              checked={availOnly}
              onChange={(e) => setAvailOnly(e.target.checked)}
              className="accent-[#28D7FF]"
            />
            Confirmed for {passengers} pax
          </label>
          <label className="flex items-center gap-2 text-slate-300">
            Max {maxDurationHrs}h
            <input
              type="range"
              min={4}
              max={20}
              value={maxDurationHrs}
              onChange={(e) => setMaxDurationHrs(Number(e.target.value))}
              className="w-20 accent-[#28D7FF]"
            />
          </label>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse text-xs">
          <thead>
            <tr className="border-b border-slate-800 text-slate-400 font-mono uppercase">
              <th className="py-2.5 pr-3">Train</th>
              <th className="py-2.5 px-2">Dep</th>
              <th className="py-2.5 px-2">Arr</th>
              <th className="py-2.5 px-2">Duration</th>
              <th className="py-2.5 px-2">Dist</th>
              <th className="py-2.5 px-2">Gen Crowd (Est.)</th>
              <th className="py-2.5 px-2">SL</th>
              <th className="py-2.5 px-2">3A</th>
              <th className="py-2.5 px-2">2A / CC</th>
              <th className="py-2.5 px-2">Delay Risk</th>
              <th className="py-2.5 px-2">Lowest Res. Fare</th>
              <th className="py-2.5 pl-2">Inspect</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {filtered.map((t) => {
              const sl = t.classes.find((c) => c.class_code === 'SL');
              const ac3 = t.classes.find((c) => c.class_code === '3A');
              const ac2OrCc =
                t.classes.find((c) => c.class_code === '2A') ||
                t.classes.find((c) => c.class_code === 'CC');
              const lowestFare = Math.min(
                ...t.classes
                  .filter((c) => c.is_reserved && c.total_fare_for_passengers !== null)
                  .map((c) => c.total_fare_for_passengers as number),
                Infinity
              );
              const isSelected = selectedTrainNumber === t.train_number;
              const crowdCat = t.crowd_prediction.crowd_category;
              const crowdColor =
                crowdCat === 'Very High' || crowdCat === 'High'
                  ? 'text-[#FF3D79]'
                  : crowdCat === 'Moderate'
                  ? 'text-[#FFB547]'
                  : 'text-[#43E39A]';

              return (
                <tr
                  key={t.train_number}
                  className={`transition ${
                    isSelected ? 'bg-[#28D7FF]/10' : 'hover:bg-[#11152A]/70'
                  }`}
                >
                  <td className="py-3 pr-3">
                    <div className="font-semibold text-white">{t.train_name}</div>
                    <div className="font-mono text-[11px] text-[#28D7FF]">
                      #{t.train_number} • {t.category}
                    </div>
                  </td>
                  <td className="py-3 px-2 font-mono text-slate-200">{t.departure_time}</td>
                  <td className="py-3 px-2 font-mono text-slate-200">{t.arrival_time}</td>
                  <td className="py-3 px-2 text-slate-300">{t.duration_formatted}</td>
                  <td className="py-3 px-2 text-slate-400">{t.distance_km} km</td>
                  <td className={`py-3 px-2 font-medium ${crowdColor}`}>
                    {crowdCat}
                    {t.crowd_prediction.crowd_index !== null && (
                      <span className="block text-[10px] text-slate-400 font-mono">
                        Idx {t.crowd_prediction.crowd_index}/100
                      </span>
                    )}
                  </td>
                  <td className="py-3 px-2">{formatClassCell(sl)}</td>
                  <td className="py-3 px-2">{formatClassCell(ac3)}</td>
                  <td className="py-3 px-2">{formatClassCell(ac2OrCc)}</td>
                  <td className="py-3 px-2">
                    <span
                      className={`px-2 py-0.5 rounded-full text-[10px] font-mono ${
                        t.delay_prediction.delay_risk === 'Low'
                          ? 'bg-[#43E39A]/15 text-[#43E39A]'
                          : t.delay_prediction.delay_risk === 'Moderate'
                          ? 'bg-[#FFB547]/15 text-[#FFB547]'
                          : 'bg-[#FF3D79]/15 text-[#FF3D79]'
                      }`}
                    >
                      {t.delay_prediction.delay_risk} ({t.delay_prediction.punctuality_score}%)
                    </span>
                  </td>
                  <td className="py-3 px-2 font-mono text-slate-200">
                    {lowestFare < Infinity ? `₹${lowestFare}` : '—'}
                  </td>
                  <td className="py-3 pl-2">
                    <button
                      onClick={() => onSelectTrain(t)}
                      className="px-2.5 py-1 rounded-lg bg-[#28D7FF]/15 border border-[#28D7FF]/40 text-[#28D7FF] hover:bg-[#28D7FF] hover:text-[#080A18] font-medium transition"
                    >
                      Details
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
