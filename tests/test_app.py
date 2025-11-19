import os
import sys
import importlib
from datetime import datetime, timedelta
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
	sys.path.insert(0, str(ROOT))

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path, monkeypatch):
	db_url = f"sqlite:///{tmp_path}/test.db"
	monkeypatch.setenv("DATABASE_URL", db_url)

	import app.db as db
	import app.models as models
	import app.main as main

	importlib.reload(db)
	importlib.reload(models)
	importlib.reload(main)

	# Recreate tables
	models.Base.metadata.drop_all(bind=db.engine)
	models.Base.metadata.create_all(bind=db.engine)

	def override_get_db():
		db_session = db.SessionLocal()
		try:
			yield db_session
		finally:
			db_session.close()

	main.app.dependency_overrides[db.get_db] = override_get_db
	with TestClient(main.app) as c:
		yield c


def create_event_payload(**overrides):
	now = datetime.utcnow()
	payload = {
		"title": "Test Event",
		"description": "A fun test event",
		"location": "Online",
		"category": "Tech",
		"type": "Webinar",
		"start_time": (now + timedelta(hours=1)).isoformat(),
		"end_time": (now + timedelta(hours=2)).isoformat(),
		"capacity": 3,
	}
	payload.update(overrides)
	return payload


def test_create_and_get_event(client):
	resp = client.post("/api/events", json=create_event_payload())
	assert resp.status_code == 201
	event = resp.json()
	assert event["id"]
	assert event["registered_count"] == 0
	assert event["remaining_seats"] == event["capacity"]

	get_resp = client.get(f"/api/events/{event['id']}")
	assert get_resp.status_code == 200
	fetched = get_resp.json()
	assert fetched["title"] == event["title"]


def test_list_events_filter(client):
	client.post("/api/events", json=create_event_payload(category="Tech", type="Workshop", title="Tech Workshop"))
	client.post("/api/events", json=create_event_payload(category="Arts", type="Meetup", title="Art Meetup"))

	resp = client.get("/api/events", params={"category": "Tech"})
	assert resp.status_code == 200
	events = resp.json()
	assert len(events) == 1
	assert events[0]["title"] == "Tech Workshop"

	resp = client.get("/api/events", params={"type": "Meetup"})
	events = resp.json()
	assert len(events) == 1
	assert events[0]["title"] == "Art Meetup"


def test_registration_flow_and_capacity(client):
	event = client.post("/api/events", json=create_event_payload(capacity=1)).json()
	ev_id = event["id"]

	ok = client.post(f"/api/events/{ev_id}/register", json={"name": "Alice", "email": "alice@example.com"})
	assert ok.status_code == 200
	data = ok.json()
	assert data["registered_count"] == 1
	assert data["remaining_seats"] == 0

	dup = client.post(f"/api/events/{ev_id}/register", json={"name": "Alice", "email": "alice@example.com"})
	assert dup.status_code == 400

	full = client.post(f"/api/events/{ev_id}/register", json={"name": "Bob", "email": "bob@example.com"})
	assert full.status_code == 400


def test_websocket_registration_notification(client):
	event = client.post("/api/events", json=create_event_payload()).json()
	ev_id = event["id"]

	with client.websocket_connect("/ws") as ws:
		resp = client.post(f"/api/events/{ev_id}/register", json={"name": "Carol", "email": "carol@example.com"})
		assert resp.status_code == 200
		msg = ws.receive_json()
		assert msg["type"] == "registration"
		assert msg["event_id"] == ev_id


def test_event_status_ended(client):
	past_start = datetime.utcnow() - timedelta(days=2)
	past_end = datetime.utcnow() - timedelta(days=1)
	payload = create_event_payload(start_time=past_start.isoformat(), end_time=past_end.isoformat())
	event = client.post("/api/events", json=payload).json()
	fetched = client.get(f"/api/events/{event['id']}").json()
	assert fetched["status"] == "ended"
