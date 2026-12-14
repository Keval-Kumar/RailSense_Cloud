"""Local Demonstration Mode provider backed by PostgreSQL/SQLite curated datasets."""
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.db_models import (
    Train, TrainStop, TrainClass, SeatAvailabilitySnapshot,
    HistoricalTrainDelay, TatkalInformation
)
from app.providers.interfaces import (
    TrainScheduleProvider, TrainBetweenStationsProvider, SeatAvailabilityProvider,
    FareProvider, TrainRunningStatusProvider, HistoricalDelayProvider, TatkalAvailabilityProvider
)


class LocalDemoProvider(
    TrainScheduleProvider,
    TrainBetweenStationsProvider,
    SeatAvailabilityProvider,
    FareProvider,
    TrainRunningStatusProvider,
    HistoricalDelayProvider,
    TatkalAvailabilityProvider,
):
    """Provides curated demonstration data clearly labelled as DEMO DATA / SIMULATED DATA."""

    def get_train_schedule(self, db: Session, train_number: str) -> Optional[Dict[str, Any]]:
        train = db.query(Train).filter(Train.train_number == train_number).first()
        if not train:
            return None
        stops = (
            db.query(TrainStop)
            .filter(TrainStop.train_number == train_number)
            .order_by(TrainStop.stop_sequence.asc())
            .all()
        )
        return {"train": train, "stops": stops, "source_type": "DEMO DATA"}

    def find_trains(self, db: Session, origin_codes: List[str], dest_codes: List[str]) -> List[Dict[str, Any]]:
        """Find trains where an origin stop precedes a destination stop."""
        if isinstance(origin_codes, str):
            origin_codes = [origin_codes]
        if isinstance(dest_codes, str):
            dest_codes = [dest_codes]

        origin_stops = db.query(TrainStop).filter(TrainStop.station_code.in_(origin_codes)).all()
        dest_stops = db.query(TrainStop).filter(TrainStop.station_code.in_(dest_codes)).all()

        dest_by_train: dict[str, list[TrainStop]] = {}
        for ds in dest_stops:
            dest_by_train.setdefault(ds.train_number, []).append(ds)

        matches: dict[str, Dict[str, Any]] = {}
        for os_stop in origin_stops:
            for ds_stop in dest_by_train.get(os_stop.train_number, []):
                if os_stop.stop_sequence < ds_stop.stop_sequence and os_stop.booking_allowed:
                    # Prefer first matching pair per train (or exact primary hub)
                    if os_stop.train_number not in matches:
                        train = db.query(Train).filter(Train.train_number == os_stop.train_number).first()
                        if train:
                            matches[os_stop.train_number] = {
                                "train": train,
                                "boarding_stop": os_stop,
                                "alighting_stop": ds_stop,
                            }
        return list(matches.values())

    def get_availability(
        self, db: Session, train_number: str, from_code: str, to_code: str, journey_date: str, class_code: str
    ) -> Dict[str, Any]:
        snap = (
            db.query(SeatAvailabilitySnapshot)
            .filter(
                SeatAvailabilitySnapshot.train_number == train_number,
                SeatAvailabilitySnapshot.from_station_code == from_code,
                SeatAvailabilitySnapshot.to_station_code == to_code,
                SeatAvailabilitySnapshot.journey_date == journey_date,
                SeatAvailabilitySnapshot.class_code == class_code,
            )
            .first()
        )
        if not snap:
            # Check train origin->dest fallback snapshot for demo dates
            train = db.query(Train).filter(Train.train_number == train_number).first()
            if train:
                snap = (
                    db.query(SeatAvailabilitySnapshot)
                    .filter(
                        SeatAvailabilitySnapshot.train_number == train_number,
                        SeatAvailabilitySnapshot.from_station_code == train.origin_station_code,
                        SeatAvailabilitySnapshot.to_station_code == train.destination_station_code,
                        SeatAvailabilitySnapshot.journey_date == journey_date,
                        SeatAvailabilitySnapshot.class_code == class_code,
                    )
                    .first()
                )
        if not snap:
            return {
                "availability_status": "UNAVAILABLE",
                "available_count": None,
                "rac_number": None,
                "wl_number": None,
                "source_type": "UNAVAILABLE",
                "source_name": "No Snapshot Available for Date",
                "data_status": "UNAVAILABLE",
                "freshness_status": "UNAVAILABLE",
                "retrieved_at": datetime.now(timezone.utc),
            }
        return {
            "availability_status": snap.availability_status,
            "available_count": snap.available_count,
            "rac_number": snap.rac_number,
            "wl_number": snap.wl_number,
            "source_type": snap.source_type,
            "source_name": snap.source_name,
            "data_status": snap.data_status,
            "freshness_status": snap.freshness_status,
            "retrieved_at": snap.retrieved_at,
        }

    def get_fare(
        self, db: Session, train_number: str, from_code: str, to_code: str, class_code: str, distance_km: float
    ) -> Dict[str, Any]:
        tc = (
            db.query(TrainClass)
            .filter(TrainClass.train_number == train_number, TrainClass.class_code == class_code)
            .first()
        )
        if not tc:
            return {"total_fare": None, "is_official_live": False, "source_type": "UNAVAILABLE"}

        base = max(45.0, round(distance_km * tc.base_fare_per_km, 0))
        res_charge = 0.0 if not tc.is_reserved else (60.0 if tc.is_ac else 20.0)
        sf_charge = 30.0 if tc.is_reserved else 15.0
        gst = round((base + res_charge + sf_charge) * 0.05, 0) if tc.is_ac else 0.0
        total = round(base + res_charge + sf_charge + gst, 0)
        return {
            "base_fare": base,
            "reservation_charge": res_charge,
            "superfast_charge": sf_charge,
            "gst_amount": gst,
            "total_fare": total,
            "is_official_live": False,
            "source_type": "SIMULATED DATA",
        }

    def get_live_status(self, train_number: str, journey_date: str) -> Dict[str, Any]:
        return {
            "train_number": train_number,
            "journey_date": journey_date,
            "live_running_status": "Live running status unavailable (no authorized live provider configured)",
            "source_type": "UNAVAILABLE",
            "retrieved_at": datetime.now(timezone.utc),
        }

    def get_historical_delays(self, db: Session, train_number: str) -> List[Dict[str, Any]]:
        rows = (
            db.query(HistoricalTrainDelay)
            .filter(HistoricalTrainDelay.train_number == train_number)
            .all()
        )
        return [
            {
                "run_date": r.run_date,
                "day_of_week": r.day_of_week,
                "season": r.season,
                "delay_minutes": r.delay_minutes,
            }
            for r in rows
        ]

    def get_tatkal_status(self, db: Session, train_number: str, class_code: str) -> Dict[str, Any]:
        row = (
            db.query(TatkalInformation)
            .filter(TatkalInformation.train_number == train_number, TatkalInformation.class_code == class_code)
            .first()
        )
        if not row:
            return {"tatkal_quota_status": "UNAVAILABLE", "tatkal_surcharge": None}
        return {
            "tatkal_quota_status": "UNAVAILABLE (Requires Authorized IRCTC/Provider Feed)",
            "tatkal_surcharge": row.tatkal_surcharge,
        }


demo_provider = LocalDemoProvider()
