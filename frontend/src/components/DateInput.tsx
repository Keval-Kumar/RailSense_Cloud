import React, { useRef } from 'react';
import { Calendar } from 'lucide-react';

interface Props {
  value: string;
  onChange: (value: string) => void;
  className?: string;
  ariaLabel?: string;
}

export const DateInput: React.FC<Props> = ({
  value,
  onChange,
  className = '',
  ariaLabel = 'Journey Date',
}) => {
  const inputRef = useRef<HTMLInputElement | null>(null);

  const openPicker = () => {
    const el = inputRef.current;
    if (!el) return;
    el.focus();
    if (typeof el.showPicker === 'function') {
      try {
        el.showPicker();
      } catch {
        // Ignore if browser blocks showPicker outside direct gesture
      }
    }
  };

  return (
    <div
      onClick={openPicker}
      className={`relative flex items-center cursor-pointer ${className}`}
    >
      <input
        ref={inputRef}
        type="date"
        value={value}
        aria-label={ariaLabel}
        onChange={(e) => onChange(e.target.value)}
        onClick={(e) => {
          e.stopPropagation();
          openPicker();
        }}
        className="w-full bg-[#11152A] border border-slate-700 rounded-xl pl-3 pr-9 py-2 text-sm text-white focus:outline-none focus:border-[#28D7FF] cursor-pointer"
      />
      <Calendar
        className="w-4 h-4 text-[#28D7FF] absolute right-3 pointer-events-none"
        aria-hidden="true"
      />
    </div>
  );
};
