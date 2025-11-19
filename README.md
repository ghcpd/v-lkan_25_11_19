# EventHub - Event Management Web Application

A modern, lightweight Event Management Web Application showcasing real-time updates, offline caching, and a clean, responsive UI.

Features:
- Browse events in card layout
- Event detail page with registration
- Real-time registration updates via WebSocket
- Search and filter events (by category and type)
- LocalStorage: recently viewed events
- Service Worker: caches pages for offline browsing
- Registration history tracking

Quick start
1. Install dependencies

    ./setup.sh

2. Launch the app

    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

3. Open http://localhost:8000

Testing

To run tests and generate a simple JSON report:

    ./run_test.sh

Docker

Build and run using Docker:

    docker build -t eventhub .
    docker run -p 8000:8000 eventhub

Troubleshooting
- If the app cannot bind to port 8000, ensure no other services are using it.
- If tests fail, see tests/test_api.py and check server logs.

API Endpoints
- GET /api/events - list events (filters: ?category=&type=)
- GET /api/events/{id} - event details
- POST /api/events/{id}/register - register (form-data: name, email)
- GET /api/events/{id}/history - registration history
- WebSocket /ws - receive real-time registration updates

