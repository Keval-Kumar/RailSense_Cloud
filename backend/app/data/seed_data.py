"""Curated Indian Railways demonstration dataset seeder for RailSense Cloud."""
from datetime import datetime, timedelta, timezone
import random
from sqlalchemy.orm import Session
from app.models.db_models import (
    Station, Train, TrainRoute, TrainStop, TrainClass, CoachComposition,
    TrainSchedule, SeatAvailabilitySnapshot, FareRecord, TatkalInformation,
    HistoricalTrainDelay, CrowdObservation, WaitlistOutcome, DataProvider, IngestionJob
)


STATIONS = [
    ("SBC", "KSR Bengaluru City Jn", "Bengaluru", "Karnataka", "Bangalore,Majestic,SBC", 12.9784, 77.5714, "SWR", True),
    ("BNC", "Bengaluru Cantt.", "Bengaluru", "Karnataka", "Bangalore Cantonment,BNC", 12.9939, 77.5980, "SWR", False),
    ("KJM", "Krishnarajapuram", "Bengaluru", "Karnataka", "KR Puram,Bangalore East,KJM", 13.0005, 77.6754, "SWR", False),
    ("SMVB", "SMVT Bengaluru", "Bengaluru", "Karnataka", "Sir M Visvesvaraya Terminal,Baiyappanahalli", 12.9959, 77.6552, "SWR", True),
    ("YPR", "Yesvantpur Jn", "Bengaluru", "Karnataka", "Yeshwanthpur,Bangalore North,YPR", 13.0238, 77.5504, "SWR", True),
    ("BWT", "Bangarapet Jn", "Bangarapet", "Karnataka", "Kolar Gold Fields,BWT", 12.9918, 78.1795, "SWR", False),
    ("JTJ", "Jolarpettai Jn", "Jolarpettai", "Tamil Nadu", "Tirupattur,JTJ", 12.5692, 78.5731, "SR", False),
    ("KPD", "Katpadi Jn", "Vellore", "Tamil Nadu", "Vellore,VIT,KPD", 12.9718, 79.1382, "SR", True),
    ("AJJ", "Arakkonam Jn", "Arakkonam", "Tamil Nadu", "AJJ", 13.0815, 79.6710, "SR", False),
    ("PER", "Perambur", "Chennai", "Tamil Nadu", "Chennai North,PER", 13.1075, 80.2442, "SR", False),
    ("MAS", "Puratchi Thalaivar Dr. MGR Chennai Central", "Chennai", "Tamil Nadu", "Chennai Central,Madras,MAS", 13.0827, 80.2750, "SR", True),
    ("MYS", "Mysuru Jn", "Mysuru", "Karnataka", "Mysore,MYS", 12.3168, 76.6458, "SWR", True),
    ("MYA", "Mandya", "Mandya", "Karnataka", "MYA", 12.5236, 76.8950, "SWR", False),
    ("HSRA", "Hosur", "Hosur", "Tamil Nadu", "HSRA", 12.7347, 77.8260, "SWR", False),
    ("SA", "Salem Jn", "Salem", "Tamil Nadu", "SA", 11.6708, 78.1180, "SR", True),
    ("ED", "Erode Jn", "Erode", "Tamil Nadu", "ED", 11.3282, 77.7267, "SR", True),
    ("TUP", "Tiruppur", "Tiruppur", "Tamil Nadu", "Tirupur,TUP", 11.1085, 77.3411, "SR", False),
    ("CBE", "Coimbatore Jn", "Coimbatore", "Tamil Nadu", "Kovai,CBE", 10.9974, 76.9669, "SR", True),
    ("HAS", "Hassan Jn", "Hassan", "Karnataka", "HAS", 13.0068, 76.1030, "SWR", False),
    ("SKLR", "Sakleshpur", "Sakleshpur", "Karnataka", "SKLR", 12.9442, 75.7866, "SWR", False),
    ("SBHR", "Subrahmanya Road", "Kukke Subrahmanya", "Karnataka", "SBHR", 12.7241, 75.5681, "SWR", False),
    ("MAQ", "Mangaluru Central", "Mangaluru", "Karnataka", "Mangalore Central,MAQ", 12.8632, 74.8427, "SR", True),
    ("MAJN", "Mangaluru Jn", "Mangaluru", "Karnataka", "Mangalore Junction,Kankanady,MAJN", 12.8744, 74.8777, "SR", True),
]

# Train definitions: (number, name, category, origin, dest, running_days, dist_km, avg_speed, gen_coaches, has_pantry)
TRAINS = [
    ("12608", "Lalbagh SF Express", "Superfast", "SBC", "MAS", "Mon,Tue,Wed,Thu,Fri,Sat,Sun", 362.0, 62.0, 4, False),
    ("12008", "MGR Chennai Central Shatabdi", "Shatabdi", "MYS", "MAS", "Mon,Tue,Thu,Fri,Sat,Sun", 500.0, 72.0, 0, True),
    ("20608", "MGR Chennai Central Vande Bharat", "Vande Bharat", "MYS", "MAS", "Mon,Tue,Thu,Fri,Sat,Sun", 500.0, 78.0, 0, True),
    ("12658", "KSR Bengaluru - Chennai Mail", "Mail/Express", "SBC", "MAS", "Mon,Tue,Wed,Thu,Fri,Sat,Sun", 362.0, 56.0, 3, False),
    ("12640", "Brindavan SF Express", "Superfast", "SBC", "MAS", "Mon,Tue,Wed,Thu,Fri,Sat,Sun", 362.0, 60.0, 4, False),
    ("16022", "Kaveri Express", "Express", "MYS", "MAS", "Mon,Tue,Wed,Thu,Fri,Sat,Sun", 500.0, 52.0, 3, False),
    ("12677", "Ernakulam Intercity SF Express", "Superfast", "SBC", "CBE", "Mon,Tue,Wed,Thu,Fri,Sat,Sun", 422.0, 59.0, 4, False),
    ("16526", "Kanyakumari Express", "Express", "SBC", "CBE", "Mon,Tue,Wed,Thu,Fri,Sat,Sun", 422.0, 51.0, 3, False),
    ("20641", "Coimbatore UDAY Express", "Double Decker", "SBC", "CBE", "Tue,Wed,Thu,Fri,Sat,Sun", 422.0, 63.0, 0, False),
    ("16511", "KSR Bengaluru - Kannur Express", "Express", "SBC", "MAQ", "Mon,Tue,Wed,Thu,Fri,Sat,Sun", 460.0, 42.0, 3, False),
    ("16585", "SMVB - Murdeshwar Express", "Express", "SMVB", "MAQ", "Mon,Tue,Wed,Thu,Fri,Sat,Sun", 472.0, 44.0, 3, False),
    ("16232", "Mysuru - Mayiladuthurai Express", "Express", "MYS", "CBE", "Mon,Tue,Wed,Thu,Fri,Sat,Sun", 528.0, 48.0, 3, False),
]

# Stops: train_number -> list of (station_code, seq, arr, dep, halt, day, dist_km, platform)
STOPS = {
    "12608": [
        ("SBC", 1, "SRC", "06:20", 0, 1, 0.0, "5"),
        ("BNC", 2, "06:30", "06:32", 2, 1, 5.0, "1"),
        ("KJM", 3, "06:44", "06:46", 2, 1, 14.0, "2"),
        ("BWT", 4, "07:28", "07:30", 2, 1, 70.0, "2"),
        ("JTJ", 5, "08:38", "08:40", 2, 1, 148.0, "3"),
        ("KPD", 6, "09:53", "09:55", 2, 1, 232.0, "1"),
        ("AJJ", 7, "10:48", "10:50", 2, 1, 293.0, "2"),
        ("PER", 8, "11:43", "11:45", 2, 1, 356.0, "3"),
        ("MAS", 9, "12:15", "DST", 0, 1, 362.0, "4"),
    ],
    "12008": [
        ("MYS", 1, "SRC", "14:15", 0, 1, 0.0, "1"),
        ("SBC", 2, "16:10", "16:15", 5, 1, 138.0, "1"),
        ("KPD", 3, "19:13", "19:15", 2, 1, 370.0, "2"),
        ("MAS", 4, "21:25", "DST", 0, 1, 500.0, "5"),
    ],
    "20608": [
        ("MYS", 1, "SRC", "13:05", 0, 1, 0.0, "1"),
        ("SBC", 2, "14:50", "14:55", 5, 1, 138.0, "8"),
        ("KJM", 3, "15:11", "15:13", 2, 1, 152.0, "1"),
        ("KPD", 4, "17:38", "17:40", 2, 1, 370.0, "2"),
        ("MAS", 5, "19:20", "DST", 0, 1, 500.0, "3"),
    ],
    "12658": [
        ("SBC", 1, "SRC", "22:40", 0, 1, 0.0, "4"),
        ("BNC", 2, "22:50", "22:52", 2, 1, 5.0, "2"),
        ("KJM", 3, "23:03", "23:05", 2, 1, 14.0, "3"),
        ("BWT", 4, "23:48", "23:50", 2, 1, 70.0, "1"),
        ("JTJ", 5, "01:08", "01:10", 2, 2, 148.0, "2"),
        ("KPD", 6, "02:18", "02:20", 2, 2, 232.0, "1"),
        ("AJJ", 7, "03:18", "03:20", 2, 2, 293.0, "3"),
        ("MAS", 8, "04:35", "DST", 0, 2, 362.0, "6"),
    ],
    "12640": [
        ("SBC", 1, "SRC", "15:10", 0, 1, 0.0, "6"),
        ("BNC", 2, "15:20", "15:22", 2, 1, 5.0, "1"),
        ("KJM", 3, "15:34", "15:36", 2, 1, 14.0, "2"),
        ("BWT", 4, "16:18", "16:20", 2, 1, 70.0, "2"),
        ("JTJ", 5, "17:28", "17:30", 2, 1, 148.0, "3"),
        ("KPD", 6, "18:38", "18:40", 2, 1, 232.0, "1"),
        ("AJJ", 7, "19:33", "19:35", 2, 1, 293.0, "2"),
        ("MAS", 8, "21:05", "DST", 0, 1, 362.0, "7"),
    ],
    "16022": [
        ("MYS", 1, "SRC", "21:00", 0, 1, 0.0, "2"),
        ("MYA", 2, "21:43", "21:45", 2, 1, 45.0, "1"),
        ("SBC", 3, "23:45", "23:50", 5, 1, 138.0, "3"),
        ("BNC", 4, "00:02", "00:04", 2, 2, 143.0, "1"),
        ("KJM", 5, "00:16", "00:18", 2, 2, 152.0, "2"),
        ("BWT", 6, "01:08", "01:10", 2, 2, 208.0, "1"),
        ("JTJ", 7, "02:33", "02:35", 2, 2, 286.0, "2"),
        ("KPD", 8, "03:48", "03:50", 2, 2, 370.0, "1"),
        ("MAS", 9, "06:15", "DST", 0, 2, 500.0, "8"),
    ],
    "12677": [
        ("SBC", 1, "SRC", "06:10", 0, 1, 0.0, "2"),
        ("HSRA", 2, "07:03", "07:05", 2, 1, 58.0, "1"),
        ("SA", 3, "09:45", "09:50", 5, 1, 250.0, "3"),
        ("ED", 4, "10:50", "10:55", 5, 1, 312.0, "2"),
        ("TUP", 5, "11:40", "11:42", 2, 1, 362.0, "1"),
        ("CBE", 6, "12:50", "DST", 0, 1, 422.0, "1"),
    ],
    "16526": [
        ("SBC", 1, "SRC", "20:00", 0, 1, 0.0, "7"),
        ("KJM", 2, "20:22", "20:24", 2, 1, 14.0, "3"),
        ("BWT", 3, "21:10", "21:12", 2, 1, 70.0, "2"),
        ("SA", 4, "00:15", "00:20", 5, 2, 250.0, "4"),
        ("ED", 5, "01:25", "01:30", 5, 2, 312.0, "1"),
        ("TUP", 6, "02:13", "02:15", 2, 2, 362.0, "2"),
        ("CBE", 7, "03:15", "DST", 0, 2, 422.0, "2"),
    ],
    "20641": [
        ("SBC", 1, "SRC", "14:15", 0, 1, 0.0, "3"),
        ("KJM", 2, "14:33", "14:35", 2, 1, 14.0, "2"),
        ("SA", 3, "17:45", "17:48", 3, 1, 250.0, "1"),
        ("ED", 4, "18:45", "18:48", 3, 1, 312.0, "2"),
        ("TUP", 5, "19:33", "19:35", 2, 1, 362.0, "1"),
        ("CBE", 6, "20:45", "DST", 0, 1, 422.0, "4"),
    ],
    "16511": [
        ("SBC", 1, "SRC", "21:35", 0, 1, 0.0, "8"),
        ("HAS", 2, "00:45", "00:50", 5, 2, 182.0, "1"),
        ("SKLR", 3, "01:55", "02:00", 5, 2, 224.0, "1"),
        ("SBHR", 4, "04:40", "04:45", 5, 2, 329.0, "1"),
        ("MAJN", 5, "06:35", "06:40", 5, 2, 454.0, "2"),
        ("MAQ", 6, "07:15", "DST", 0, 2, 460.0, "1"),
    ],
    "16585": [
        ("SMVB", 1, "SRC", "20:15", 0, 1, 0.0, "2"),
        ("MYS", 2, "23:10", "23:15", 5, 1, 150.0, "3"),
        ("HAS", 3, "01:40", "01:45", 5, 2, 268.0, "2"),
        ("SKLR", 4, "02:50", "02:55", 5, 2, 310.0, "1"),
        ("SBHR", 5, "05:30", "05:35", 5, 2, 415.0, "1"),
        ("MAJN", 6, "07:20", "07:25", 5, 2, 466.0, "1"),
        ("MAQ", 7, "07:55", "DST", 0, 2, 472.0, "2"),
    ],
    "16232": [
        ("MYS", 1, "SRC", "16:15", 0, 1, 0.0, "4"),
        ("MYA", 2, "16:58", "17:00", 2, 1, 45.0, "1"),
        ("SBC", 3, "18:55", "19:05", 10, 1, 138.0, "5"),
        ("HSRA", 4, "20:03", "20:05", 2, 1, 196.0, "1"),
        ("SA", 5, "23:25", "23:30", 5, 1, 388.0, "2"),
        ("ED", 6, "00:30", "00:35", 5, 2, 450.0, "1"),
        ("CBE", 7, "02:20", "DST", 0, 2, 528.0, "3"),
    ],
}

CLASSES_BY_CATEGORY = {
    "Superfast": [
        ("GN", "General / Unreserved", False, False, 0.42),
        ("2S", "Second Sitting", False, True, 0.55),
        ("SL", "Sleeper Class", False, True, 0.85),
        ("3A", "AC 3 Tier", True, True, 2.15),
        ("2A", "AC 2 Tier", True, True, 3.05),
        ("CC", "AC Chair Car", True, True, 1.75),
    ],
    "Mail/Express": [
        ("GN", "General / Unreserved", False, False, 0.40),
        ("SL", "Sleeper Class", False, True, 0.82),
        ("3A", "AC 3 Tier", True, True, 2.05),
        ("2A", "AC 2 Tier", True, True, 2.95),
        ("1A", "AC First Class", True, True, 4.90),
    ],
    "Express": [
        ("GN", "General / Unreserved", False, False, 0.38),
        ("SL", "Sleeper Class", False, True, 0.78),
        ("3A", "AC 3 Tier", True, True, 1.98),
        ("2A", "AC 2 Tier", True, True, 2.85),
    ],
    "Shatabdi": [
        ("CC", "AC Chair Car", True, True, 2.35),
        ("EC", "Executive Chair Car", True, True, 4.20),
    ],
    "Vande Bharat": [
        ("CC", "AC Chair Car", True, True, 2.65),
        ("EC", "Executive Chair Car", True, True, 4.85),
    ],
    "Double Decker": [
        ("CC", "AC Chair Car", True, True, 1.95),
    ],
}


def _build_coaches(category: str):
    if category in ("Shatabdi", "Vande Bharat"):
        return [
            ("ENG", "ENG", 0), ("E1", "EC", 56), ("C1", "CC", 78), ("C2", "CC", 78),
            ("C3", "CC", 78), ("C4", "CC", 78), ("C5", "CC", 78), ("C6", "CC", 78),
            ("C7", "CC", 78), ("E2", "EC", 56),
        ]
    if category == "Double Decker":
        return [
            ("ENG", "ENG", 0), ("C1", "CC", 120), ("C2", "CC", 120), ("C3", "CC", 120),
            ("C4", "CC", 120), ("C5", "CC", 120), ("C6", "CC", 120),
        ]
    return [
        ("ENG", "ENG", 0), ("SLR1", "SLR", 0), ("GS1", "GN", 90), ("GS2", "GN", 90),
        ("S1", "SL", 72), ("S2", "SL", 72), ("S3", "SL", 72), ("S4", "SL", 72),
        ("B1", "3A", 64), ("B2", "3A", 64), ("B3", "3A", 64),
        ("A1", "2A", 46), ("GS3", "GN", 90), ("SLR2", "SLR", 0),
    ]


def seed_database(db: Session) -> dict[str, int]:
    """Idempotently seed all demo stations, trains, stops, classes, availability, delays, and waitlist data."""
    if db.query(Station).count() > 0:
        return {"status": 0, "stations": db.query(Station).count(), "trains": db.query(Train).count()}

    for code, name, city, state, aliases, lat, lon, zone, hub in STATIONS:
        db.add(Station(
            code=code, name=name, city=city, state=state, aliases=aliases,
            latitude=lat, longitude=lon, zone=zone, is_major_hub=hub
        ))
    db.flush()

    for num, name, cat, orig, dest, days, dist, spd, gen_cnt, pantry in TRAINS:
        db.add(Train(
            train_number=num, train_name=name, category=cat,
            origin_station_code=orig, destination_station_code=dest,
            running_days=days, distance_km=dist, avg_speed_kmph=spd,
            general_coaches_count=gen_cnt, has_pantry=pantry,
            source_type="DEMO DATA", source_name="RailSense Curated Dataset"
        ))
        stops = STOPS[num]
        db.add(TrainRoute(
            train_number=num,
            route_name=f"{orig} - {dest} Corridor",
            corridor_code=f"{orig}-{dest}",
            total_stops=len(stops),
            total_distance_km=dist,
        ))
        db.add(TrainSchedule(train_number=num, data_status="DEMO DATA"))
        for st_code, seq, arr, dep, halt, day, d_km, pf in stops:
            db.add(TrainStop(
                train_number=num, station_code=st_code, stop_sequence=seq,
                arrival_time=arr, departure_time=dep, halt_minutes=halt,
                day_number=day, distance_from_origin_km=d_km, platform_number=pf,
                booking_allowed=True
            ))
        for cls_code, cls_name, is_ac, is_res, rate in CLASSES_BY_CATEGORY[cat]:
            db.add(TrainClass(
                train_number=num, class_code=cls_code, class_name=cls_name,
                is_ac=is_ac, is_reserved=is_res, base_fare_per_km=rate
            ))
            if is_res:
                db.add(TatkalInformation(
                    train_number=num, class_code=cls_code, tatkal_available=True,
                    tatkal_quota_status="DEMO_CHECK_OPEN_WINDOW",
                    tatkal_surcharge=200.0 if is_ac else 100.0,
                ))
        for pos, (c_label, c_code, cap) in enumerate(_build_coaches(cat), start=1):
            db.add(CoachComposition(
                train_number=num, position=pos, coach_label=c_label,
                class_code=c_code, capacity=cap, is_verified=True
            ))
    db.flush()

    # Seed realistic availability snapshots for key dates including 2026-12-25 and next 14 days
    rng = random.Random(42)
    base_date = datetime(2026, 12, 14, tzinfo=timezone.utc)
    target_dates = [(base_date + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(0, 20)]
    if "2026-12-25" not in target_dates:
        target_dates.append("2026-12-25")

    # Deterministic realistic availability for 2026-12-25 SBC->MAS so user's exact example is rich & clear
    dec25_overrides = {
        ("12608", "SBC", "MAS", "SL"): ("WL", None, None, 18),
        ("12608", "SBC", "MAS", "3A"): ("AVAILABLE", 6, None, None),
        ("12608", "SBC", "MAS", "2A"): ("AVAILABLE", 4, None, None),
        ("12608", "SBC", "MAS", "2S"): ("RAC", None, 4, None),
        ("12608", "KJM", "MAS", "SL"): ("AVAILABLE", 8, None, None),
        ("12658", "SBC", "MAS", "SL"): ("WL", None, None, 24),
        ("12658", "KJM", "MAS", "SL"): ("AVAILABLE", 5, None, None),
        ("12658", "SBC", "MAS", "3A"): ("AVAILABLE", 11, None, None),
        ("12658", "SBC", "MAS", "2A"): ("AVAILABLE", 2, None, None),
        ("12008", "SBC", "MAS", "CC"): ("AVAILABLE", 19, None, None),
        ("12008", "SBC", "MAS", "EC"): ("AVAILABLE", 5, None, None),
        ("20608", "SBC", "MAS", "CC"): ("RAC", None, 3, None),
        ("20608", "SBC", "MAS", "EC"): ("AVAILABLE", 7, None, None),
        ("12640", "SBC", "MAS", "SL"): ("AVAILABLE", 14, None, None),
        ("12640", "SBC", "MAS", "3A"): ("AVAILABLE", 2, None, None),
        ("16022", "SBC", "MAS", "SL"): ("RAC", None, 6, None),
        ("16022", "SBC", "MAS", "3A"): ("WL", None, None, 9),
    }

    for num, _, cat, orig, dest, _, _, _, _, _ in TRAINS:
        for d_str in target_dates:
            for cls_code, _, _, is_res, _ in CLASSES_BY_CATEGORY[cat]:
                if not is_res:
                    continue
                override = dec25_overrides.get((num, orig, dest, cls_code)) if d_str == "2026-12-25" else None
                if override:
                    st, avail, rac, wl = override
                else:
                    roll = rng.random()
                    if roll < 0.50:
                        st, avail, rac, wl = "AVAILABLE", rng.randint(1, 32), None, None
                    elif roll < 0.72:
                        st, avail, rac, wl = "RAC", None, rng.randint(1, 14), None
                    else:
                        st, avail, rac, wl = "WL", None, None, rng.randint(2, 42)
                db.add(SeatAvailabilitySnapshot(
                    train_number=num, from_station_code=orig, to_station_code=dest,
                    journey_date=d_str, class_code=cls_code, quota="GN",
                    availability_status=st, available_count=avail, rac_number=rac, wl_number=wl,
                    source_type="SIMULATED DATA", source_name="RailSense Local Demo Adapter",
                    data_status="SIMULATED DATA", freshness_status="DEMO SNAPSHOT"
                ))
        # Also add KJM->MAS overrides for 2026-12-25
        for (t_no, f_st, t_st, c_cd), (st, avail, rac, wl) in dec25_overrides.items():
            if t_no == num and f_st != orig:
                db.add(SeatAvailabilitySnapshot(
                    train_number=num, from_station_code=f_st, to_station_code=t_st,
                    journey_date="2026-12-25", class_code=c_cd, quota="GN",
                    availability_status=st, available_count=avail, rac_number=rac, wl_number=wl,
                    source_type="SIMULATED DATA", source_name="RailSense Local Demo Adapter",
                    data_status="SIMULATED DATA", freshness_status="DEMO SNAPSHOT"
                ))

    # Historical delay records (60 runs per train for meaningful ML / statistics)
    seasons = ["Winter", "Summer", "Monsoon", "Post-Monsoon"]
    base_delay_profile = {
        "20608": (4, 6), "12008": (6, 8), "12608": (12, 12), "12640": (15, 14),
        "12658": (18, 16), "16022": (26, 22), "12677": (14, 13), "16526": (24, 20),
        "20641": (9, 10), "16511": (32, 24), "16585": (28, 22), "16232": (25, 18),
    }
    for num, _, _, _, dest, _, _, _, _, _ in TRAINS:
        mu, sigma = base_delay_profile.get(num, (15, 15))
        for i in range(60):
            run_dt = base_date - timedelta(days=i + 1)
            dow = run_dt.weekday()
            season = seasons[(run_dt.month % 12) // 3]
            season_extra = 8 if season == "Monsoon" else 0
            delay = max(0, int(rng.gauss(mu + season_extra + (3 if dow >= 4 else 0), sigma)))
            db.add(HistoricalTrainDelay(
                train_number=num, station_code=dest,
                run_date=run_dt.strftime("%Y-%m-%d"), day_of_week=dow, season=season,
                scheduled_arrival_min=600, actual_arrival_min=600 + delay, delay_minutes=delay,
                source_type="HISTORICAL DATA"
            ))

    # Historical waitlist outcomes (for trains with sufficient data vs insufficient data)
    for num in ["12608", "12658", "12640", "12677"]:
        for _ in range(45):
            dbd = rng.randint(1, 30)
            init_wl = rng.randint(1, 45)
            prob = max(0.05, min(0.95, 0.85 - (init_wl * 0.018) + (dbd * 0.012)))
            confirmed = rng.random() < prob
            db.add(WaitlistOutcome(
                train_number=num, class_code=rng.choice(["SL", "3A", "2A"]),
                journey_date="2026-11-15", days_before_departure=dbd,
                initial_wl=init_wl, confirmed=confirmed, source_type="HISTORICAL DATA"
            ))

    # Seed sample passenger crowd reports
    db.add(CrowdObservation(
        train_number="12608", journey_date="2026-12-25",
        station_or_segment="SBC -> KJM", coach_type="GENERAL",
        crowd_level="High", crowd_index=76, source_type="USER REPORTED",
        reporter_hash="demo_seed_1", expires_at=datetime.now(timezone.utc) + timedelta(days=15)
    ))

    db.add(DataProvider(
        provider_key="local_demo_adapter",
        provider_name="RailSense Local Demonstration Provider",
        mode="LOCAL_DEMO", is_active=True, status="ACTIVE"
    ))
    db.add(IngestionJob(
        job_name="initial_demo_seed", status="COMPLETED",
        records_processed=len(TRAINS) + len(STATIONS),
        details="Seeded curated Indian Railways demo dataset.",
        finished_at=datetime.now(timezone.utc)
    ))

    db.commit()
    return {"status": 1, "stations": len(STATIONS), "trains": len(TRAINS)}
