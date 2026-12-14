# System Architecture

RailSense Cloud is structured as a modular, containerized, service-oriented web application:

```
[ React + Vite + Three.js Frontend (Netlify / Nginx) ]
                         |
                         v
            [ Nginx API Gateway (:8000) ]
            (Rate Limiting + Least-Conn LB)
                 /                 \
                v                   v
       [ backend-1 ]           [ backend-2 ]   <-- FastAPI Stateless Workers
                \                 /
     +-----------+-------+-------+-----------+
     |           |       |       |           |
     v           v       v       v           v
[PostgreSQL] [Redis] [MinIO] [ML Engine] [Prometheus]
     ^
     |
[ Background Worker ] (Cleanup, Scheduled ML Evaluation)
```

## Service Responsibilities
1. **Frontend Service (`frontend/`)**: React 18, TypeScript, Tailwind CSS, Three.js 3D train, Recharts, Framer Motion.
2. **API Gateway (`infra/nginx/nginx.conf`)**: Rate limits (`30r/s`) and load-balances across `backend-1` and `backend-2`.
3. **Train Information Service (`backend/app/services/train_service.py`)**: Station autocomplete, route matching, schedules, coach composition.
4. **Availability & Tatkal Service (`backend/app/services/availability_service.py`)**: Multi-passenger seat fit (`ALL_CONFIRMED`, `PARTIAL_CONFIRMED`, `RAC_OR_WL`) and configurable Tatkal rules.
5. **Crowd Prediction Service (`backend/app/services/crowd_service.py`)**: Random Forest inference + moderated passenger crowd reports.
6. **Delay Prediction Service (`backend/app/services/delay_service.py`)**: Historical punctuality and delay probability (`>15m`, `>30m`, `>60m`).
7. **Recommendation Service (`backend/app/services/recommendation_service.py`)**: Multi-criteria ranking and Boarding Station Intelligence.
8. **Cloud Operations Service (`backend/app/services/cloud_service.py`)**: Health checks, cache telemetry, and Prometheus metrics.
