import React from 'react';
import { BookOpen, Cpu, ShieldCheck, Database } from 'lucide-react';

export const HowItWorksPage: React.FC = () => {
  return (
    <div className="max-w-5xl mx-auto px-4 py-8 space-y-6">
      <div className="glass-card rounded-2xl p-6">
        <div className="flex items-center gap-2.5 mb-2">
          <BookOpen className="w-6 h-6 text-[#28D7FF]" />
          <h1 className="text-2xl font-display font-bold text-white">How RailSense Cloud Works</h1>
        </div>
        <p className="text-sm text-slate-300 leading-relaxed">
          RailSense Cloud combines a distributed cloud-native microservice architecture with Scikit-learn machine learning
          pipelines to help passengers decide which train to choose, which station to board from, which class fits their
          group size, and what crowding or delay risks to expect.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="glass-card rounded-2xl p-5">
          <Database className="w-6 h-6 text-[#28D7FF] mb-3" />
          <h2 className="font-semibold text-white mb-1.5">1. Modular Data Providers</h2>
          <p className="text-xs text-slate-300 leading-relaxed">
            Abstract interfaces separate schedules, availability, fares, and delays from the core engine. Every record
            carries source type, freshness status, and timestamp—never mixing simulated and live data.
          </p>
        </div>
        <div className="glass-card rounded-2xl p-5">
          <Cpu className="w-6 h-6 text-[#FF3D79] mb-3" />
          <h2 className="font-semibold text-white mb-1.5">2. ML Inference Engines</h2>
          <p className="text-xs text-slate-300 leading-relaxed">
            Random Forest &amp; Gradient Boosting models predict unreserved general coach crowding (0–100 index + category)
            and waitlist confirmation probabilities when sufficient historical outcome data exists.
          </p>
        </div>
        <div className="glass-card rounded-2xl p-5">
          <ShieldCheck className="w-6 h-6 text-[#43E39A] mb-3" />
          <h2 className="font-semibold text-white mb-1.5">3. Explainable Recommendations</h2>
          <p className="text-xs text-slate-300 leading-relaxed">
            Ranks trains across Best Overall, Best Seat Chance, Best Budget, Fastest, Least Crowded, and Most Reliable—with
            explicit multi-passenger seat-fit checks and legal boarding station alternatives.
          </p>
        </div>
      </div>
    </div>
  );
};
