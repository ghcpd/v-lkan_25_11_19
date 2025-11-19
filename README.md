# EventHub – Event Management Web Application

EventHub is a modern, responsive web app for creating, browsing, and registering for events with real-time updates, offline support, and user-friendly UI/UX.

## Features

- **Event Browsing:** Card layout with title, date/time, location, remaining seats; detailed pages show description, registrations, status.
- **Search & Filter:** Filter by date, category, and type; full-text search on title/description.
- **Event Registration:** Simple form; updates registration counts and remaining seats in real time; button switches to **Registered** state.
- **Real-time:** WebSocket push notifications on new registrations; UI updates automatically.
- **Dynamic UX:** Buttons disable when events end; statuses (upcoming/ongoing/ended) computed on the fly.
- **History & Offline:** Recently viewed events stored in `localStorage`; service worker caches viewed events & static assets for offline access.

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy (SQLite)
- **Frontend:** Jinja templates, Vanilla JS, modern CSS
- **Real-time:** WebSockets
- **Offline:** Service Worker, `localStorage`

## Project Structure

See `PROJECT_STRUCTURE.md` for a tree view of the repository.

## Quick Start (Local)

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Initialize DB
python -c "from app.db import Base, engine; Base.metadata.create_all(bind=engine)"

# Run the app
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open http://localhost:8000 in your browser.

## Docker

```bash
docker build -t eventhub .
docker run --rm -p 8000:8000 -e DATABASE_URL=sqlite:///./events.db eventhub
```

## API Reference

- `GET /api/events` – List events (query params: `category`, `type`, `start_date`, `end_date`)
- `GET /api/events/{id}` – Event details (with status, registered_count, remaining_seats)
- `POST /api/events` – Create event (body: title, description, location, category?, type?, start_time, end_time, capacity)
- `POST /api/events/{id}/register` – Register for event (body: name, email)
- `GET /health` – Health check
- `WebSocket /ws` – Live “registration” notifications

## Frontend UX Notes

- Home page shows filters, event cards, and a **Recently Viewed** section (from `localStorage`).
- Detail page auto-updates counts via WebSocket and disables registration after end time or when full.
- Service worker caches static assets and visited event pages for offline viewing.

## Offline & PWA

- Service worker: `app/static/sw.js`
- Manifest: `app/static/manifest.json` (icon at `app/static/icons/icon.svg`)

## Tests

Run tests:

```bash
./run_test.sh  # or: python -m pytest
```

`setup.sh` installs dependencies, initializes the DB, and runs pytest.

## Troubleshooting

- **Port in use:** Change `--port` or stop the conflicting service.
- **WebSocket blocked:** Ensure proxies/firewalls allow WS; try direct `ws://localhost:8000/ws`.
- **DB write issues in Docker:** Mount a volume or ensure container user has write permission to the working directory.
- **Stale service worker:** Clear site data/cache or run `navigator.serviceWorker.getRegistrations().then(rs => rs.forEach(r => r.unregister()))` in the console.

## License

MIT (or adapt as needed).