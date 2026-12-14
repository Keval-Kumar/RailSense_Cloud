import React, { useState } from 'react';
import { NavLink } from 'react-router-dom';
import {
  Train, Search, Compass, BarChart3, Cloud, HelpCircle, Info, Settings, Menu, X, BookOpen, Sun, Moon
} from 'lucide-react';

interface Props {
  onOpenTerms: () => void;
  theme: 'dark' | 'light';
  onToggleTheme: () => void;
}

const NAV_ITEMS = [
  { to: '/', label: 'Home', icon: Train },
  { to: '/plan', label: 'Plan Journey', icon: Search },
  { to: '/explorer', label: 'Train Explorer', icon: Compass },
  { to: '/analytics', label: 'Analytics', icon: BarChart3 },
  { to: '/cloud', label: 'Cloud Ops', icon: Cloud },
  { to: '/how-it-works', label: 'How It Works', icon: BookOpen },
  { to: '/about', label: 'About', icon: Info },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export const Navbar: React.FC<Props> = ({ onOpenTerms, theme, onToggleTheme }) => {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <header
      className={`sticky top-0 z-40 backdrop-blur-xl border-b transition-colors ${
        theme === 'dark'
          ? 'bg-[#080A18]/90 border-slate-800/80 text-slate-100'
          : 'bg-white/90 border-slate-200 text-slate-900'
      }`}
    >
      <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between gap-3">
        <NavLink to="/" className="flex items-center gap-2.5 shrink-0">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[#28D7FF] to-[#FF3D79] p-[1px]">
            <div
              className={`w-full h-full rounded-[11px] flex items-center justify-center ${
                theme === 'dark' ? 'bg-[#080A18]' : 'bg-white'
              }`}
            >
              <Train className="w-5 h-5 text-[#28D7FF]" />
            </div>
          </div>
          <div>
            <div className="font-display font-bold text-sm tracking-wider">
              RAILSENSE <span className="text-[#28D7FF]">CLOUD</span>
            </div>
            <div className="text-[10px] font-mono text-slate-400 hidden sm:block">
              INTELLIGENT RAILWAY CONTROL
            </div>
          </div>
        </NavLink>

        <nav className="hidden lg:flex items-center gap-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium transition ${
                  isActive
                    ? 'bg-[#28D7FF]/15 text-[#0284c7] dark:text-[#28D7FF] border border-[#28D7FF]/30'
                    : theme === 'dark'
                    ? 'text-slate-300 hover:text-white hover:bg-slate-800/60'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }`
              }
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <button
            onClick={onToggleTheme}
            className={`p-2 rounded-lg border transition ${
              theme === 'dark'
                ? 'bg-[#191E35] border-slate-700 text-amber-300 hover:border-[#28D7FF]'
                : 'bg-slate-100 border-slate-300 text-slate-700 hover:border-cyan-600'
            }`}
            aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`}
            title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`}
          >
            {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </button>

          <button
            onClick={onOpenTerms}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border transition ${
              theme === 'dark'
                ? 'bg-[#191E35] border-slate-700 text-slate-200 hover:border-[#28D7FF]'
                : 'bg-slate-100 border-slate-300 text-slate-800 hover:border-cyan-600'
            }`}
          >
            <HelpCircle className="w-3.5 h-3.5 text-[#28D7FF]" />
            <span className="hidden sm:inline">Railway Terms</span>
          </button>
          <button
            onClick={() => setMobileOpen(!mobileOpen)}
            className="lg:hidden p-2 rounded-lg text-slate-400 hover:bg-slate-800/40"
            aria-label="Toggle menu"
          >
            {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div
          className={`lg:hidden border-t px-4 py-3 grid grid-cols-2 gap-2 ${
            theme === 'dark' ? 'border-slate-800 bg-[#080A18]' : 'border-slate-200 bg-white'
          }`}
        >
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-medium ${
                  isActive
                    ? 'bg-[#28D7FF]/15 text-[#28D7FF]'
                    : theme === 'dark'
                    ? 'text-slate-300 bg-[#11152A]'
                    : 'text-slate-700 bg-slate-100'
                }`
              }
            >
              <Icon className="w-4 h-4" />
              <span>{label}</span>
            </NavLink>
          ))}
        </div>
      )}
    </header>
  );
};
