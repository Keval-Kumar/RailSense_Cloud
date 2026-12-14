import React, { useState } from 'react';
import { X, HelpCircle, Sparkles } from 'lucide-react';

interface Props {
  isOpen: boolean;
  onClose: () => void;
}

const TERMS = [
  {
    code: 'GENERAL / UNRESERVED (GN / GS)',
    desc: 'A ticket that allows travel in an unreserved general coach without a pre-assigned seat or berth. Crowding varies significantly by day and route.',
  },
  {
    code: 'SL — Sleeper Class',
    desc: 'Non-AC reserved sleeping coaches with 3-tier berths. Affordable for overnight travel.',
  },
  {
    code: '3A — AC 3 Tier',
    desc: 'Air-conditioned three-tier sleeper accommodation. Balanced comfort and price.',
  },
  {
    code: '2A — AC 2 Tier',
    desc: 'Air-conditioned two-tier sleeper accommodation with curtains and more space.',
  },
  {
    code: '1A — AC First Class',
    desc: 'Air-conditioned first-class lockable cabins/coupes; highest comfort and fare.',
  },
  {
    code: 'RAC — Reservation Against Cancellation',
    desc: 'You can board the train with a shared sitting/side-lower arrangement, and may be upgraded to a full berth if cancellations occur.',
  },
  {
    code: 'WL — Waiting List',
    desc: 'Your ticket is waiting for confirmation. If an e-ticket remains fully waitlisted after chart preparation, it is automatically cancelled per railway rules.',
  },
  {
    code: 'GN — General Quota',
    desc: 'The primary reservation quota open to all passengers for normal advance booking.',
  },
  {
    code: 'TATKAL',
    desc: 'A reservation quota for eligible last-minute journeys (typically opens 1 day before origin departure: 10 AM AC, 11 AM Non-AC), subject to official IRCTC rules.',
  },
];

export const RailwayTermsModal: React.FC<Props> = ({ isOpen, onClose }) => {
  const [tripType, setTripType] = useState<'overnight' | 'day' | 'budget'>('overnight');
  const [wantAc, setWantAc] = useState<boolean>(true);

  if (!isOpen) return null;

  const getClassAdvice = () => {
    if (tripType === 'budget') {
      return 'Consider Second Sitting (2S) for daytime or Sleeper (SL) for overnight. General (GN) is cheapest but has no guaranteed seat.';
    }
    if (tripType === 'day') {
      return wantAc
        ? 'AC Chair Car (CC) or Executive Chair Car (EC) on Shatabdi / Vande Bharat / Intercity trains offer comfortable daytime seating.'
        : 'Second Sitting (2S) gives you a reserved seat at a lower fare for daytime journeys.';
    }
    return wantAc
      ? 'Compare 3AC (3A) for value AC overnight travel and 2AC (2A) for quieter 2-tier cabins.'
      : 'Sleeper Class (SL) is suitable if you are travelling overnight without AC and want a reserved berth.';
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 backdrop-blur-sm p-4">
      <div className="glass-card rounded-2xl max-w-3xl w-full max-h-[88vh] overflow-y-auto p-6">
        <div className="flex items-center justify-between border-b border-slate-700/60 pb-4 mb-5">
          <div className="flex items-center gap-2.5">
            <HelpCircle className="w-6 h-6 text-[#28D7FF]" />
            <h2 className="text-xl font-display font-bold text-white">
              Explain Railway Terms & Class Assistant
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
            aria-label="Close modal"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Which class should I choose? assistant */}
        <div className="rounded-xl bg-[#11152A] border border-[#28D7FF]/30 p-4 mb-6">
          <div className="flex items-center gap-2 text-[#28D7FF] font-semibold mb-3">
            <Sparkles className="w-4 h-4" />
            <span>Which class should I choose?</span>
          </div>
          <div className="flex flex-wrap gap-2 mb-3">
            {(['overnight', 'day', 'budget'] as const).map((t) => (
              <button
                key={t}
                onClick={() => setTripType(t)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium capitalize transition ${
                  tripType === t
                    ? 'bg-[#28D7FF] text-[#080A18] font-semibold'
                    : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
                }`}
              >
                {t} journey
              </button>
            ))}
            <button
              onClick={() => setWantAc(!wantAc)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition ${
                wantAc
                  ? 'bg-[#FF3D79]/20 text-[#FF3D79] border border-[#FF3D79]/40'
                  : 'bg-slate-800 text-slate-300'
              }`}
            >
              {wantAc ? 'Prefer AC: Yes' : 'Prefer AC: No'}
            </button>
          </div>
          <p className="text-sm text-slate-200 leading-relaxed">{getClassAdvice()}</p>
          <p className="text-[11px] text-slate-400 mt-1">
            Note: Recommendations are informational guidance only and do not guarantee ticket confirmation.
          </p>
        </div>

        {/* Glossary */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {TERMS.map((item) => (
            <div key={item.code} className="rounded-xl bg-[#11152A]/80 border border-slate-800 p-3.5">
              <div className="text-xs font-mono font-semibold text-[#28D7FF] mb-1">{item.code}</div>
              <p className="text-xs text-slate-300 leading-relaxed">{item.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
