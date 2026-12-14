import React, { useEffect, useState } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Navbar } from './components/Navbar';
import { RailwayTermsModal } from './components/RailwayTermsModal';
import { HomePage } from './pages/HomePage';
import { PlanJourneyPage } from './pages/PlanJourneyPage';
import { TrainExplorerPage } from './pages/TrainExplorerPage';
import { AnalyticsPage } from './pages/AnalyticsPage';
import { CloudArchitecturePage } from './pages/CloudArchitecturePage';
import { HowItWorksPage } from './pages/HowItWorksPage';
import { AboutPage } from './pages/AboutPage';
import { SettingsPage } from './pages/SettingsPage';

export function App() {
  const [termsOpen, setTermsOpen] = useState(false);
  const [reducedMotion, setReducedMotion] = useState(false);
  const [theme, setTheme] = useState<'dark' | 'light'>(() => {
    const saved = localStorage.getItem('railsense_theme');
    return saved === 'light' ? 'light' : 'dark';
  });

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'light') {
      root.classList.remove('dark');
      root.classList.add('light');
    } else {
      root.classList.remove('light');
      root.classList.add('dark');
    }
    localStorage.setItem('railsense_theme', theme);
  }, [theme]);

  const toggleTheme = () => setTheme((t) => (t === 'dark' ? 'light' : 'dark'));

  return (
    <BrowserRouter>
      <div
        className={`min-h-screen flex flex-col transition-colors ${
          theme === 'dark' ? 'bg-[#080A18] text-slate-100' : 'bg-[#F1F5F9] text-slate-900'
        }`}
      >
        <Navbar onOpenTerms={() => setTermsOpen(true)} theme={theme} onToggleTheme={toggleTheme} />
        <main className="flex-1">
          <Routes>
            <Route path="/" element={<HomePage reducedMotion={reducedMotion} theme={theme} />} />
            <Route path="/plan" element={<PlanJourneyPage />} />
            <Route path="/explorer" element={<TrainExplorerPage />} />
            <Route path="/analytics" element={<AnalyticsPage reducedMotion={reducedMotion} theme={theme} />} />
            <Route path="/cloud" element={<CloudArchitecturePage />} />
            <Route path="/how-it-works" element={<HowItWorksPage />} />
            <Route path="/about" element={<AboutPage />} />
            <Route
              path="/settings"
              element={<SettingsPage reducedMotion={reducedMotion} setReducedMotion={setReducedMotion} />}
            />
          </Routes>
        </main>
        <footer
          className={`border-t py-4 text-center text-xs ${
            theme === 'dark' ? 'border-slate-800/80 text-slate-500' : 'border-slate-200 text-slate-600'
          }`}
        >
          RailSense Cloud • Final-Year B.E. CSE (Data Science) Cloud Computing Project • Local Demo Mode
        </footer>
        <RailwayTermsModal isOpen={termsOpen} onClose={() => setTermsOpen(false)} />
      </div>
    </BrowserRouter>
  );
}

export default App;
