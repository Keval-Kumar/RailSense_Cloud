import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Cloud, Server, Database, HardDrive, Cpu, Activity, RefreshCw, ArrowRight } from 'lucide-react';
import { api } from '../services/api';

const FLOW_STEPS = [
  { id: 'frontend', label: 'React + Vite UI', sub: 'Netlify CDN' },
  { id: 'gateway', label: 'Nginx API Gateway', sub: 'Rate Limit & LB' },
  { id: 'api', label: 'FastAPI Cluster', sub: 'backend-1 / backend-2' },
  { id: 'cache', label: 'Redis Cache', sub: 'Schedule & Route TTL' },
  { id: 'db', label: 'PostgreSQL / SQLite', sub: 'Relational Schema' },
  { id: 'ml', label: 'ML & Recommender', sub: 'RF Crowd + Delay' },
];

export const CloudArchitecturePage: React.FC = () => {
  const [health, setHealth] = useState<any>(null);
  const [activeHop, setActiveHop] = useState(0);

  const fetchHealth = () => {
    api.getCloudHealth().then(setHealth).catch(() => setHealth(null));
  };

  useEffect(() => {
    fetchHealth();
    const timer = setInterval(() => {
      setActiveHop((prev) => (prev + 1) % FLOW_STEPS.length);
    }, 900);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      <div className="glass-card rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-2.5">
          <Cloud className="w-6 h-6 text-[#28D7FF]" />
          <div>
            <h1 className="text-xl font-display font-bold text-white">Cloud Operations &amp; Architecture</h1>
            <p className="text-xs text-slate-400">
              {health?.environment || 'Local Cloud Simulation'} • Live service telemetry &amp; request flow
            </p>
          </div>
        </div>
        <button
          onClick={fetchHealth}
          className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-[#11152A] border border-slate-700 text-xs text-[#28D7FF] hover:border-[#28D7FF]"
        >
          <RefreshCw className="w-3.5 h-3.5" /> Refresh Telemetry
        </button>
      </div>

      {/* Animated Request Flow */}
      <div className="glass-card rounded-2xl p-5">
        <h2 className="text-sm font-semibold text-white mb-4">
          Distributed Request-Flow Animation (Journey Search Path)
        </h2>
        <div className="flex flex-wrap items-center justify-between gap-2">
          {FLOW_STEPS.map((step, idx) => {
            const isActive = idx === activeHop;
            return (
              <React.Fragment key={step.id}>
                <motion.div
                  animate={{ scale: isActive ? 1.05 : 1 }}
                  className={`flex-1 min-w-[130px] rounded-xl p-3 border text-center transition ${
                    isActive
                      ? 'bg-[#28D7FF]/20 border-[#28D7FF] glow-cyan'
                      : 'bg-[#11152A] border-slate-800'
                  }`}
                >
                  <div className="text-xs font-semibold text-white">{step.label}</div>
                  <div className="text-[10px] font-mono text-slate-400 mt-0.5">{step.sub}</div>
                </motion.div>
                {idx < FLOW_STEPS.length - 1 && (
                  <ArrowRight
                    className={`w-4 h-4 shrink-0 ${
                      isActive ? 'text-[#28D7FF]' : 'text-slate-600'
                    }`}
                  />
                )}
              </React.Fragment>
            );
          })}
        </div>
      </div>

      {/* Service Health Cards */}
      {health && (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="glass-card rounded-2xl p-4">
              <div className="flex items-center gap-2 text-xs text-slate-400 mb-1">
                <Server className="w-4 h-4 text-[#28D7FF]" /> API Gateway &amp; Instance
              </div>
              <div className="text-lg font-mono font-bold text-[#43E39A]">
                {health.services.api_gateway.status.toUpperCase()}
              </div>
              <div className="text-xs text-slate-400 mt-1">Instance: {health.instance_id}</div>
            </div>

            <div className="glass-card rounded-2xl p-4">
              <div className="flex items-center gap-2 text-xs text-slate-400 mb-1">
                <Database className="w-4 h-4 text-[#28D7FF]" /> Database Service
              </div>
              <div className="text-lg font-mono font-bold text-[#43E39A]">
                {health.services.database.status.toUpperCase()}
              </div>
              <div className="text-xs text-slate-400 mt-1">Backend: {health.services.database.backend}</div>
            </div>

            <div className="glass-card rounded-2xl p-4">
              <div className="flex items-center gap-2 text-xs text-slate-400 mb-1">
                <Activity className="w-4 h-4 text-[#FFB547]" /> Cache (Redis / Fallback)
              </div>
              <div className="text-lg font-mono font-bold text-white">
                {health.services.cache.hits} Hits / {health.services.cache.misses} Miss
              </div>
              <div className="text-xs text-slate-400 mt-1">Mode: {health.services.cache.mode}</div>
            </div>

            <div className="glass-card rounded-2xl p-4">
              <div className="flex items-center gap-2 text-xs text-slate-400 mb-1">
                <HardDrive className="w-4 h-4 text-[#FF3D79]" /> Object Storage (MinIO)
              </div>
              <div className="text-lg font-mono font-bold text-white">
                {health.services.object_storage.status.toUpperCase()}
              </div>
              <div className="text-xs text-slate-400 mt-1">Bucket: {health.services.object_storage.bucket}</div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <div className="glass-card rounded-2xl p-5">
              <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
                <Cpu className="w-4 h-4 text-[#28D7FF]" /> API Telemetry &amp; Latency
              </h3>
              <div className="grid grid-cols-3 gap-3 text-center">
                <div className="bg-[#11152A] rounded-xl p-3 border border-slate-800">
                  <div className="text-[11px] text-slate-400">Requests</div>
                  <div className="text-xl font-mono font-bold text-white">{health.telemetry.total_requests}</div>
                </div>
                <div className="bg-[#11152A] rounded-xl p-3 border border-slate-800">
                  <div className="text-[11px] text-slate-400">Avg Latency</div>
                  <div className="text-xl font-mono font-bold text-[#28D7FF]">{health.telemetry.avg_latency_ms} ms</div>
                </div>
                <div className="bg-[#11152A] rounded-xl p-3 border border-slate-800">
                  <div className="text-[11px] text-slate-400">Errors</div>
                  <div className="text-xl font-mono font-bold text-[#43E39A]">{health.telemetry.error_count}</div>
                </div>
              </div>
            </div>

            <div className="glass-card rounded-2xl p-5">
              <h3 className="text-sm font-semibold text-white mb-3">Background Worker Jobs</h3>
              <div className="space-y-2 text-xs">
                {health.background_jobs.map((j: any, i: number) => (
                  <div key={i} className="bg-[#11152A] border border-slate-800 rounded-xl px-3 py-2 flex justify-between">
                    <div>
                      <div className="font-mono text-white">{j.job_name}</div>
                      <div className="text-slate-400">{j.details}</div>
                    </div>
                    <span className="font-mono text-[#43E39A]">{j.status}</span>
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
