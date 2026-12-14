# Project Limitations & Ethical Guardrails

1. **Local Demonstration Data**: Without an authorized live railway API key, seat availability, fares, and historical delay records use curated demonstration datasets clearly labelled `DEMO DATA`, `SIMULATED DATA`, or `HISTORICAL DATA`.
2. **No Live IRCTC Scraping or Automated Booking**: RailSense Cloud never scrapes IRCTC, bypasses CAPTCHAs/OTPs/Aadhaar, or handles payments. It links passengers to official IRCTC booking portals.
3. **Crowd Index Interpretation**: The General Coach Crowd Index (`0–100`) is an ML-estimated demand indicator, not a physical passenger count or guaranteed vacant seat count.
4. **Illustrative Coach Heatmap**: When coach-by-coach sensor/live occupancy data is unavailable, the coach heatmap is explicitly labelled as an illustrative train-level visualization.
5. **No Unverified Demographics**: The platform does not display fabricated live passenger demographics, safety incident counts, or station footfall statistics.
