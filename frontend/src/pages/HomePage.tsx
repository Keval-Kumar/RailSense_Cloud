import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  ArrowRight, Cpu, ShieldCheck, Activity, Sparkles, Train as TrainIcon, RotateCw, Camera
} from 'lucide-react';
import { Train3D, type TrainMetricMode, type CameraPreset } from '../components/Train3D';
import { DataFreshnessBadge } from '../components/DataFreshnessBadge';
import { DateInput } from '../components/DateInput';

interface Props {
  reducedMotion: boolean;
  theme: 'dark' | 'light';
}

export const HomePage: React.FC<Props> = ({ reducedMotion, theme }) => {
  const navigate = useNavigate();
  const [selectedCoach, setSelectedCoach] = useState<string | null>('GS1');
  const [metricMode, setMetricMode] = useState<TrainMetricMode>('crowd');
  const [cameraPreset, setCameraPreset] = useState<CameraPreset>('hero');
  const [autoRotate360, setAutoRotate360] = useState(true);

  const [origin, setOrigin] = useState('Bengaluru');
  const [destination, setDestination] = useState('Chennai');
  const [journeyDate, setJourneyDate] = useState('2026-12-25');
  const [passengers, setPassengers] = useState(3);

  const handleQuickSearch = (e: React.FormEvent) => {
    e.preventDefault();
    navigate(
      `/plan?origin=${encodeURIComponent(origin)}&destination=${encodeURIComponent(
        destination
      )}&date=${encodeURIComponent(journeyDate)}&passengers=${passengers}`
    );
  };

  return (
    <div className="min-h-screen cyber-grid-bg">
      <div className="max-w-7xl mx-auto px-4 pt-6 pb-16">
        {/* Top Banner */}
        <div className="flex flex-wrap items-center justify-between gap-4 mb-5">
          <div>
            <div className="flex flex-wrap items-center gap-2 mb-2">
              <DataFreshnessBadge status="DEMO DATA" label="LOCAL CLOUD SIMULATION" />
              <DataFreshnessBadge status="HISTORICAL DATA" label="ML CROWD & DELAY MODELS" />
            </div>
            <h1
              className={`text-3xl md:text-5xl font-display font-extrabold tracking-tight ${
                theme === 'dark' ? 'text-white' : 'text-slate-900'
              }`}
            >
              RAILSENSE <span className="text-[#28D7FF]">CLOUD</span>
            </h1>
            <p className={`text-sm md:text-base mt-1 ${theme === 'dark' ? 'text-slate-300' : 'text-slate-600'}`}>
              &ldquo;Don&apos;t just find a train. Find the smartest way to travel.&rdquo;
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {(['crowd', 'class', 'delay'] as const).map((m) => (
              <button
                key={m}
                onClick={() => setMetricMode(m)}
                className={`px-3 py-1.5 rounded-lg text-xs font-mono uppercase transition ${
                  metricMode === m
                    ? 'bg-[#28D7FF] text-[#080A18] font-bold glow-cyan'
                    : 'bg-[#191E35] text-slate-300 border border-slate-700 hover:border-[#28D7FF]/50'
                }`}
              >
                {m} View
              </button>
            ))}
          </div>
        </div>

        {/* Main 360-Degree 3D Train Command Center */}
        <div className="relative mb-7">
          <div className="glass-card rounded-3xl p-2 md:p-4 relative overflow-hidden">
            {/* 3D Camera & Rotation Toolbar */}
            <div className="flex flex-wrap items-center justify-between gap-2 px-2 pb-2">
              <div className="flex flex-wrap items-center gap-1.5 text-xs">
                <Camera className="w-3.5 h-3.5 text-[#28D7FF] mr-1" />
                {([
                  ['hero', '3/4 Hero'],
                  ['side', 'Full Rake Side'],
                  ['aerial', 'Aerial 3D'],
                  ['front', 'Loco Front'],
                ] as const).map(([preset, label]) => (
                  <button
                    key={preset}
                    onClick={() => setCameraPreset(preset)}
                    className={`px-2.5 py-1 rounded-lg font-mono text-[11px] transition ${
                      cameraPreset === preset
                        ? 'bg-[#28D7FF]/25 text-[#28D7FF] border border-[#28D7FF]/50'
                        : 'bg-[#11152A] text-slate-300 border border-slate-700/60 hover:border-[#28D7FF]/40'
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </div>
              <button
                onClick={() => setAutoRotate360(!autoRotate360)}
                className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-lg font-mono text-[11px] border transition ${
                  autoRotate360
                    ? 'bg-[#43E39A]/15 border-[#43E39A]/40 text-[#43E39A]'
                    : 'bg-[#11152A] border-slate-700 text-slate-400'
                }`}
              >
                <RotateCw className={`w-3.5 h-3.5 ${autoRotate360 && !reducedMotion ? 'animate-spin' : ''}`} />
                360° Auto-Rotate: {autoRotate360 ? 'ON' : 'OFF'}
              </button>
            </div>

            <Train3D
              selectedCoach={selectedCoach}
              onSelectCoach={setSelectedCoach}
              metricMode={metricMode}
              crowdIndex={78}
              reducedMotion={reducedMotion}
              theme={theme}
              autoRotate360={autoRotate360}
              cameraPreset={cameraPreset}
              heightClass="h-[430px] md:h-[520px]"
            />

            {/* Floating Translucent Analytics Cards */}
            <motion.div
              initial={reducedMotion ? false : { opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4 }}
              className="hidden md:block absolute top-14 left-5 glass-card rounded-xl p-3.5 w-60 pointer-events-none"
            >
              <div className="flex items-center justify-between text-[11px] font-mono text-[#28D7FF] mb-1">
                <span>SELECTED COACH</span>
                <span>{selectedCoach || 'GS1'}</span>
              </div>
              <div className="text-sm font-semibold text-white">
                {selectedCoach?.startsWith('GS')
                  ? 'General Unreserved (Est. High)'
                  : selectedCoach?.startsWith('S') && selectedCoach !== 'SLR1' && selectedCoach !== 'SLR2'
                  ? 'Sleeper Class (SL)'
                  : selectedCoach?.startsWith('B')
                  ? 'AC 3 Tier (3A)'
                  : selectedCoach === 'ENG'
                  ? 'WAP-7 Electric Locomotive'
                  : selectedCoach?.startsWith('SLR')
                  ? 'Guard / Luggage Brake Van'
                  : 'AC 2 Tier (2A)'}
              </div>
              <div className="text-[11px] text-slate-400 mt-1">
                14-Coach LHB Rake • Click any coach on the 3D train
              </div>
            </motion.div>

            <motion.div
              initial={reducedMotion ? false : { opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
              className="hidden md:block absolute top-14 right-5 glass-card-pink rounded-xl p-3.5 w-64 pointer-events-none"
            >
              <div className="flex items-center justify-between text-[11px] font-mono text-[#FF3D79] mb-1">
                <span>CROWD ML ENGINE</span>
                <span>RF + GB</span>
              </div>
              <div className="text-lg font-display font-bold text-white">
                78 / 100 <span className="text-xs font-sans font-normal text-[#FFB547]">High Est.</span>
              </div>
              <div className="text-[11px] text-slate-300 mt-0.5">
                Weekend &amp; holiday corridor demand model
              </div>
            </motion.div>
          </div>
        </div>

        {/* Quick Journey Search Card */}
        <form
          onSubmit={handleQuickSearch}
          className="glass-card rounded-2xl p-5 mb-10 border border-[#28D7FF]/30"
        >
          <div className="flex items-center gap-2 text-xs font-mono text-[#28D7FF] uppercase mb-3">
            <Sparkles className="w-4 h-4" />
            <span>Intelligent Journey Search</span>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
            <div>
              <label className="block text-[11px] text-slate-400 mb-1">Departure City / Station</label>
              <input
                value={origin}
                onChange={(e) => setOrigin(e.target.value)}
                className="w-full bg-[#11152A] border border-slate-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-[#28D7FF]"
                placeholder="e.g. Bengaluru or SBC"
              />
            </div>
            <div>
              <label className="block text-[11px] text-slate-400 mb-1">Destination City / Station</label>
              <input
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                className="w-full bg-[#11152A] border border-slate-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-[#28D7FF]"
                placeholder="e.g. Chennai or MAS"
              />
            </div>
            <div>
              <label className="block text-[11px] text-slate-400 mb-1">Journey Date</label>
              <DateInput value={journeyDate} onChange={setJourneyDate} />
            </div>
            <div>
              <label className="block text-[11px] text-slate-400 mb-1">Passengers</label>
              <select
                value={passengers}
                onChange={(e) => setPassengers(Number(e.target.value))}
                className="w-full bg-[#11152A] border border-slate-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-[#28D7FF]"
              >
                {[1, 2, 3, 4, 5, 6].map((n) => (
                  <option key={n} value={n}>
                    {n} Passenger{n > 1 ? 's' : ''}
                  </option>
                ))}
              </select>
            </div>
            <div className="flex items-end">
              <button
                type="submit"
                className="w-full flex items-center justify-center gap-2 bg-gradient-to-r from-[#28D7FF] to-[#0ea5e9] text-[#080A18] font-bold rounded-xl px-4 py-2.5 text-sm hover:opacity-95 transition glow-cyan"
              >
                <span>Analyze Best Trains</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </form>

        {/* Feature Pillars */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          <div className="glass-card rounded-2xl p-5">
            <TrainIcon className="w-6 h-6 text-[#28D7FF] mb-3" />
            <h3 className="font-semibold text-white mb-1">Boarding Station Intelligence</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Evaluates valid scheduled stops like KJM or BWT when primary hubs have waitlists, checking booking rules and segment availability.
            </p>
          </div>
          <div className="glass-card rounded-2xl p-5">
            <Cpu className="w-6 h-6 text-[#FF3D79] mb-3" />
            <h3 className="font-semibold text-white mb-1">ML Crowd &amp; Delay Predictions</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Scikit-learn Random Forest &amp; Gradient Boosting models estimate general coach crowding and historical delay probabilities.
            </p>
          </div>
          <div className="glass-card rounded-2xl p-5">
            <div className="flex items-center gap-2 mb-3">
              <Activity className="w-6 h-6 text-[#43E39A]" />
              <ShieldCheck className="w-5 h-5 text-[#FFB547]" />
            </div>
            <h3 className="font-semibold text-white mb-1">Distributed Cloud Architecture</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Nginx load balancer, multi-instance FastAPI, PostgreSQL, Redis cache, MinIO object storage, background worker &amp; Prometheus.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
