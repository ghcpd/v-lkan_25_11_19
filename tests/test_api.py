from datetime import datetime, timedelta


def future_date(days=1):
    return (datetime.utcnow() + timedelta(days=days)).date().isoformat()


def test_list_events_returns_seeded(client):
    response = client.get("/api/events")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) >= 3


def test_create_event_and_register(client):
    event_payload = {
        "title": "PyTest Summit",
        "description": "Testing strategies and automation clinic.",
        "category": "Technology",
        "eventType": "Virtual",
        "eventDate": future_date(3),
        "startTime": "13:30",
        "location": "Remote",
        "capacity": 2,
    }
    create_response = client.post("/api/events", json=event_payload)
    assert create_response.status_code == 201
    event_id = create_response.get_json()["id"]

    register = client.post(
        f"/api/events/{event_id}/register",
        json={"name": "Ava", "email": "ava@example.com"},
    )
    assert register.status_code == 200
    payload = register.get_json()
    assert payload["event"]["registeredCount"] == 1
    assert payload["event"]["remainingSeats"] == 1


def test_registration_blocked_when_full(client):
    event_payload = {
        "title": "Focus Group",
        "description": "Intimate design critique.",
        "category": "Design",
        "eventType": "In-Person",
        "eventDate": future_date(),
        "startTime": "10:00",
        "location": "Studio",
        "capacity": 1,
    }
    event_id = client.post("/api/events", json=event_payload).get_json()["id"]
    ok = client.post(
        f"/api/events/{event_id}/register",
        json={"name": "Jon", "email": "jon@example.com"},
    )
    assert ok.status_code == 200
    second = client.post(
        f"/api/events/{event_id}/register",
        json={"name": "Mia", "email": "mia@example.com"},
    )
    assert second.status_code == 400
    assert "fully booked" in second.get_json()["error"]


def test_filters_by_category(client):
    response = client.get("/api/events?category=Design")
    assert response.status_code == 200
    data = response.get_json()
    assert all(event["category"] == "Design" for event in data)


def test_metrics_endpoint(client):
    response = client.get("/api/metrics")
    assert response.status_code == 200
    data = response.get_json()
    assert {"upcomingEvents", "openSeats", "registrationsToday"} <= data.keys()
