import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { DataFreshnessBadge } from '../src/components/DataFreshnessBadge';
import { RailwayTermsModal } from '../src/components/RailwayTermsModal';
import { CoachHeatmap } from '../src/components/CoachHeatmap';

describe('RailSense Cloud UI Components', () => {
  it('renders DataFreshnessBadge with accurate label', () => {
    render(<DataFreshnessBadge status="DEMO DATA" />);
    expect(screen.getByText('DEMO DATA')).toBeInTheDocument();
  });

  it('renders RailwayTermsModal and explains RAC & Tatkal', () => {
    render(<RailwayTermsModal isOpen={true} onClose={() => {}} />);
    expect(screen.getByText(/Explain Railway Terms/i)).toBeInTheDocument();
    expect(screen.getByText(/RAC — Reservation Against Cancellation/i)).toBeInTheDocument();
    expect(screen.getByText(/TATKAL/i)).toBeInTheDocument();
  });

  it('renders CoachHeatmap and handles coach selection', () => {
    let selected = '';
    const coaches = [
      { position: 1, coach_label: 'ENG', class_code: 'ENG', capacity: 0, is_verified: true },
      { position: 2, coach_label: 'GS1', class_code: 'GN', capacity: 90, is_verified: true },
    ];
    render(
      <CoachHeatmap
        coaches={coaches}
        selectedCoach="ENG"
        onSelectCoach={(c) => {
          selected = c;
        }}
        crowdCategory="High"
        crowdIndex={78}
        heatmapLabel="Illustrative train-level visualization"
      />
    );
    fireEvent.click(screen.getByText('GS1'));
    expect(selected).toBe('GS1');
  });
});
