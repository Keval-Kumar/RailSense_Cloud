import React from 'react';
import { Info } from 'lucide-react';

export const AboutPage: React.FC = () => {
  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <div className="glass-card rounded-2xl p-6 space-y-4">
        <div className="flex items-center gap-2.5">
          <Info className="w-6 h-6 text-[#28D7FF]" />
          <h1 className="text-2xl font-display font-bold text-white">About RailSense Cloud</h1>
        </div>
        <p className="text-sm text-slate-300 leading-relaxed">
          RailSense Cloud is a final-year B.E. CSE (Data Science) Cloud Computing project designed to demonstrate real
          distributed cloud architecture, containerization, database engineering, and machine learning applied to Indian
          railway passenger decision support.
        </p>
        <div className="rounded-xl bg-[#11152A] border border-slate-800 p-4 text-xs text-slate-300 space-y-2">
          <div className="font-semibold text-[#FFB547]">Important Scope &amp; Transparency Notice</div>
          <ul className="list-disc pl-5 space-y-1">
            <li>Operates in Local Demonstration Mode unless an authorized live railway API provider is configured.</li>
            <li>Does not scrape IRCTC, bypass CAPTCHA/OTP/Aadhaar, or automate ticket booking or payments.</li>
            <li>All simulated availability, fare estimates, and ML crowd indices are explicitly labelled in the UI.</li>
          </ul>
        </div>
      </div>
    </div>
  );
};
