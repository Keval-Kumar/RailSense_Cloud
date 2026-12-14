import React from 'react';

interface Props {
  status: string;
  label?: string;
}

const STYLES: Record<string, string> = {
  'LIVE DATA': 'bg-emerald-500/15 text-emerald-300 border-emerald-400/40',
  'HISTORICAL DATA': 'bg-cyan-500/15 text-cyan-300 border-cyan-400/40',
  'SIMULATED DATA': 'bg-amber-500/15 text-amber-300 border-amber-400/40',
  'DEMO DATA': 'bg-amber-500/15 text-amber-300 border-amber-400/40',
  'USER REPORTED': 'bg-pink-500/15 text-pink-300 border-pink-400/40',
  UNAVAILABLE: 'bg-slate-600/25 text-slate-300 border-slate-500/40',
};

export const DataFreshnessBadge: React.FC<Props> = ({ status, label }) => {
  const cls = STYLES[status] || STYLES.UNAVAILABLE;
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2 py-0.5 text-[11px] font-mono uppercase tracking-wider rounded-full border ${cls}`}
    >
      <span className="w-1.5 h-1.5 rounded-full bg-current" />
      {label || status}
    </span>
  );
};
