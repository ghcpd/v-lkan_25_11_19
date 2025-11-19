import datetime
from threading import Lock

_lock = Lock()

class EventStore:
    def __init__(self):
        self._events = {}
        # seed
        now = datetime.datetime.utcnow()
        self._events = {
            1: {
                'id': 1,
                'title': 'Intro to Cybersecurity',
                'datetime': (now + datetime.timedelta(days=2)).isoformat(),
                'location': 'Room A',
                'capacity': 30,
                'registered': 2,
                'category': 'Security',
                'type': 'Workshop',
                'description': 'Hands-on guide to basic security concepts.'
            },
            2: {
                'id': 2,
                'title': 'Advanced Networking',
                'datetime': (now + datetime.timedelta(days=5)).isoformat(),
                'location': 'Room B',
                'capacity': 20,
                'registered': 15,
                'category': 'Networking',
                'type': 'Lecture',
                'description': 'Deep dive into routing and switching.'
            }
        }

    def list_events(self, filters=None):
        if not filters:
            return list(self._events.values())
        out = []
        for e in self._events.values():
            ok = True
            if 'category' in filters and filters['category'] and e['category'] != filters['category']:
                ok = False
            if 'type' in filters and filters['type'] and e['type'] != filters['type']:
                ok = False
            out.append(e) if ok else None
        return out

    def get(self, event_id):
        return self._events.get(event_id)

    def register(self, event_id, user_data):
        with _lock:
            e = self._events.get(event_id)
            if not e:
                return None
            if e['registered'] >= e['capacity']:
                return False
            e['registered'] += 1
            return True

store = EventStore()
