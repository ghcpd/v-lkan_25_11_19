import time
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture(scope='module')
def client():
    with TestClient(app) as c:
        yield c

def test_list_events(client):
    r = client.get('/api/events')
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) >= 1

def test_event_detail(client):
    r = client.get('/api/events')
    data = r.json()
    ev = data[0]
    r2 = client.get(f"/api/events/{ev['id']}")
    assert r2.status_code == 200
    data2 = r2.json()
    assert data2['id'] == ev['id']

def test_register_and_counts(client):
    # ensure there's capacity
    r = client.get('/api/events')
    ev = r.json()[0]
    # perform a registration
    data = {'name':'Test User','email':'test@example.com'}
    r = client.post(f"/api/events/{ev['id']}/register", data=data)
    assert r.status_code == 200
    body = r.json()
    assert body['status'] == 'ok'
    # verify counts
    r2 = client.get(f"/api/events/{ev['id']}")
    d2 = r2.json()
    assert d2['registered'] >= 1

def test_websocket_notifications(client):
    with client.websocket_connect('/ws') as websocket:
        # trigger a registration
        r = client.get('/api/events')
        ev = r.json()[0]
        data = {'name':'WS User','email':'ws@example.com'}
        rr = client.post(f"/api/events/{ev['id']}/register", data=data)
        assert rr.status_code == 200
        # wait briefly and read message
        msg = websocket.receive_json()
        assert msg['type'] == 'registration'
        assert msg['event_id'] == ev['id']
