import React from 'react';
import type { CoachInfo } from '../types';

interface Props {
  coaches: CoachInfo[];
  selectedCoach: string | null;
  onSelectCoach: (label: string) => void;
  crowdCategory?: string;
  crowdIndex?: number | null;
  heatmapLabel: string;
}

export const CoachHeatmap: React.FC<Props> = ({
  coaches,
  selectedCoach,
  onSelectCoach,
  crowdCategory = 'Moderate',
  crowdIndex,
  heatmapLabel,
}) => {
  const getColor = (c: CoachInfo) => {
    if (c.class_code === 'ENG' || c.class_code === 'SLR') return 'border-slate-600 bg-slate-800/70 text-slate-300';
    if (c.class_code === 'GN') {
      if (crowdCategory === 'Very High' || crowdCategory === 'High') {
        return 'border-[#FF3D79] bg-[#FF3D79]/20 text-[#FF3D79]';
      }
      if (crowdCategory === 'Moderate') {
        return 'border-[#FFB547] bg-[#FFB547]/20 text-[#FFB547]';
      }
      return 'border-[#43E39A] bg-[#43E39A]/20 text-[#43E39A]';
    }
    if (c.class_code === 'SL') return 'border-[#FFB547]/60 bg-[#FFB547]/10 text-[#FFB547]';
    return 'border-[#28D7FF]/60 bg-[#28D7FF]/10 text-[#28D7FF]';
  };

  return (
    <div className="glass-card rounded-2xl p-4">
      <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
        <div>
          <h3 className="text-sm font-semibold text-white">Interactive Coach Heatmap</h3>
          <p className="text-[11px] text-slate-400">{heatmapLabel}</p>
        </div>
        {crowdIndex !== null && crowdIndex !== undefined && (
          <span className="text-xs font-mono px-2.5 py-1 rounded-full bg-[#11152A] border border-slate-700 text-slate-200">
            Estimated General Crowd Index: <strong className="text-[#28D7FF]">{crowdIndex}/100</strong>
          </span>
        )}
      </div>
      <div className="flex items-center gap-1.5 overflow-x-auto pb-2">
        {coaches.map((c) => {
          const isSel = selectedCoach === c.coach_label;
          return (
            <button
              key={c.coach_label}
              onClick={() => onSelectCoach(c.coach_label)}
              className={`min-w-[54px] px-2.5 py-2 rounded-lg border text-center transition ${getColor(c)} ${
                isSel ? 'ring-2 ring-white scale-105' : 'hover:scale-105'
              }`}
            >
              <div className="text-xs font-mono font-bold">{c.coach_label}</div>
              <div className="text-[10px] opacity-80">{c.class_code}</div>
            </button>
          );
        })}
      </div>
    </div>
  );
};
