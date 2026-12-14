import React from 'react';
import { Settings } from 'lucide-react';

interface Props {
  reducedMotion: boolean;
  setReducedMotion: (val: boolean) => void;
}

export const SettingsPage: React.FC<Props> = ({ reducedMotion, setReducedMotion }) => {
  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <div className="glass-card rounded-2xl p-6 space-y-5">
        <div className="flex items-center gap-2.5">
          <Settings className="w-6 h-6 text-[#28D7FF]" />
          <h1 className="text-xl font-display font-bold text-white">Application Settings</h1>
        </div>

        <div className="flex items-center justify-between bg-[#11152A] border border-slate-800 rounded-xl p-4">
          <div>
            <div className="text-sm font-semibold text-white">Reduced Motion Mode</div>
            <div className="text-xs text-slate-400">
              Disables continuous 3D train rotation and page motion effects for lower-end devices or accessibility.
            </div>
          </div>
          <button
            onClick={() => setReducedMotion(!reducedMotion)}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition ${
              reducedMotion
                ? 'bg-[#43E39A] text-[#080A18]'
                : 'bg-slate-800 text-slate-200 hover:bg-slate-700'
            }`}
          >
            {reducedMotion ? 'Enabled' : 'Disabled'}
          </button>
        </div>

        <div className="bg-[#11152A] border border-slate-800 rounded-xl p-4 text-xs text-slate-300 space-y-1">
          <div className="font-semibold text-white">Active Data Mode</div>
          <div>LOCAL_DEMO (Curated Indian Railways Demonstration Dataset + Scikit-learn ML Inference)</div>
        </div>
      </div>
    </div>
  );
};
