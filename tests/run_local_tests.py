import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from run import app

c = app.test_client()

def assert_equal(a,b,msg=None):
    assert a==b, msg or f"{a} != {b}"

print('Testing list events')
r = c.get('/api/events')
print('status', r.status_code)
assert_equal(r.status_code, 200)
print('Count', len(r.get_json()))

print('Testing event detail')
r = c.get('/api/events/1')
print('status', r.status_code)
assert_equal(r.status_code, 200)
print('event id', r.get_json().get('id'))

print('Testing register')
r = c.post('/api/events/1/register', json={'name':'X','email':'x@x.com'})
print('status', r.status_code)
assert r.status_code in (200,409)

print('All tests passed')
