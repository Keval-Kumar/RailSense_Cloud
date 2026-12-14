# Testing Guide

## Backend Tests (Pytest)
Tests cover station autocomplete, Bengaluru→Chennai (3 passengers), Mysuru→Mangaluru, Bengaluru→Coimbatore, Mysuru→Coimbatore, date validation, crowd/delay/waitlist ML predictions, insufficient-data guards, Tatkal origin-date calculations, crowd report submission, and cloud health.
```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```

## Frontend Tests (Vitest)
Tests verify `DataFreshnessBadge`, `RailwayTermsModal` (including RAC & Tatkal explanations), and `CoachHeatmap` interactive selection.
```powershell
cd frontend
npm test
```

## Production Build Verification
```powershell
cd frontend
npm run build
```
