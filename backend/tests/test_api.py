"""Pytest integration & ML tests for RailSense Cloud backend."""
import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_root_and_cloud_health(client):
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["service"] == "RailSense Cloud"

    health = client.get("/api/v1/cloud/health")
    assert health.status_code == 200
    body = health.json()
    assert body["services"]["database"]["status"] == "connected"
    assert body["services"]["api_gateway"]["status"] == "healthy"


def test_station_autocomplete(client):
    res = client.get("/api/v1/stations/search?q=Bengaluru")
    assert res.status_code == 200
    codes = [s["code"] for s in res.json()["stations"]]
    assert "SBC" in codes
    assert "KJM" in codes


def test_bengaluru_to_chennai_3_passengers(client):
    res = client.post(
        "/api/v1/recommendations",
        json={
            "origin": "Bengaluru",
            "destination": "Chennai",
            "journey_date": "2026-12-25",
            "passengers": 3,
            "preferred_class": "ALL",
            "preferred_time": "ANY",
            "preference": "best_overall",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert len(data["trains"]) >= 4
    rec_cats = {r["category"] for r in data["recommendations"]}
    assert {"BEST_OVERALL", "BEST_SEAT_CHANCE", "BEST_BUDGET"}.issubset(rec_cats)

    # Check 3-passenger fit evaluation on 12608
    lalbagh = next(t for t in data["trains"] if t["train_number"] == "12608")
    sl = next(c for c in lalbagh["classes"] if c["class_code"] == "SL")
    assert sl["passenger_fit_status"] == "RAC_OR_WL"
    ac3 = next(c for c in lalbagh["classes"] if c["class_code"] == "3A")
    assert ac3["passenger_fit_status"] == "ALL_CONFIRMED"
    # Boarding station intelligence should include KJM or BWT
    alt_codes = [a["station_code"] for a in lalbagh["boarding_alternatives"]]
    assert "KJM" in alt_codes


def test_other_indian_routes(client):
    for orig, dest in [("Mysuru", "Mangaluru"), ("Bengaluru", "Coimbatore"), ("Mysuru", "Coimbatore")]:
        res = client.get(
            f"/api/v1/trains/between-stations?origin={orig}&destination={dest}&journey_date=2026-12-25&passengers=2"
        )
        assert res.status_code == 200
        assert len(res.json()["trains"]) >= 1


def test_invalid_date_validation(client):
    res = client.get("/api/v1/trains/between-stations?origin=SBC&destination=MAS&journey_date=bad-date")
    assert res.status_code == 422


def test_train_details_and_schedule(client):
    res = client.get("/api/v1/trains/12608")
    assert res.status_code == 200
    assert res.json()["train_name"] == "Lalbagh SF Express"
    assert len(res.json()["stops"]) >= 5


def test_crowd_and_delay_predictions(client):
    crowd = client.post("/api/v1/predictions/crowd", json={"train_number": "12608", "journey_date": "2026-12-25"})
    assert crowd.status_code == 200
    assert crowd.json()["crowd_category"] in ("Low", "Moderate", "High", "Very High")
    assert crowd.json()["crowd_index"] is not None

    delay = client.post("/api/v1/predictions/delay", json={"train_number": "12608", "journey_date": "2026-12-25"})
    assert delay.status_code == 200
    assert delay.json()["sample_size"] >= 10
    assert "unavailable" in delay.json()["live_running_status"].lower()


def test_waitlist_prediction_and_insufficient_data(client):
    ok = client.post(
        "/api/v1/predictions/waitlist",
        json={
            "train_number": "12608",
            "class_code": "SL",
            "journey_date": "2026-12-25",
            "days_before_departure": 12,
            "initial_wl": 18,
        },
    )
    assert ok.status_code == 200
    assert ok.json()["confirmation_probability"] is not None

    insuff = client.post(
        "/api/v1/predictions/waitlist",
        json={
            "train_number": "20608",
            "class_code": "CC",
            "journey_date": "2026-12-25",
            "days_before_departure": 12,
            "initial_wl": 10,
        },
    )
    assert insuff.status_code == 200
    assert insuff.json()["confirmation_probability"] is None
    assert "insufficient" in insuff.json()["status_message"].lower()


def test_tatkal_guidance_and_crowd_report(client):
    tatkal = client.get("/api/v1/tatkal?train_number=12608&journey_date=2026-12-25")
    assert tatkal.status_code == 200
    classes = {c["class_code"]: c for c in tatkal.json()["classes"]}
    assert classes["3A"]["tatkal_booking_open_time"] == "10:00"
    assert classes["SL"]["tatkal_booking_open_time"] == "11:00"
    assert classes["SL"]["tatkal_booking_open_date"] == "2026-12-24"

    rep = client.post(
        "/api/v1/crowd-reports",
        json={
            "train_number": "12608",
            "journey_date": "2026-12-25",
            "station_or_segment": "SBC -> KJM",
            "coach_type": "GENERAL",
            "crowd_level": "High",
        },
    )
    assert rep.status_code == 200
    assert rep.json()["source_type"] == "USER REPORTED"
