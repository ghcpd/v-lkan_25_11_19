import json
import pytest
from run import app

@pytest.fixture
def client():
    app.testing=True
    with app.test_client() as c:
        yield c

def test_list_events(client):
    r = client.get('/api/events')
    assert r.status_code==200
    data = r.get_json()
    assert isinstance(data, list)

def test_event_detail(client):
    r = client.get('/api/events/1')
    assert r.status_code==200
    ev = r.get_json()
    assert ev['id']==1

def test_register(client):
    r = client.post('/api/events/1/register', json={'name':'x','email':'y@example.com'})
    assert r.status_code==200 or r.status_code==409
