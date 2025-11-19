# Pulse Events – Real-time Event Management

Pulse Events is a modern web application that allows teams to create, browse, and register for experiences. It combines a Flask API, WebSocket-powered notifications, offline-first browsing, and a responsive UI so attendees always see accurate availability.

## Highlights

- **Event catalog** – Card-based layout with live status, rich filtering, and graceful degradation when offline.
- **Dynamic registrations** – Inline registration form with optimistic UI, automatic button state changes, and live seat counts via Socket.IO pushes.
- **Creation workflow** – Built-in event composer with instant propagation to the catalog plus history logging.
- **History + analytics** – Event timeline, recently viewed memories stored in LocalStorage, and aggregated metrics endpoint.
- **Offline resilience** – Service worker caches pages + API responses; LocalStorage preserves recent cards for reference.

## Tech Stack

- Python 3.11, Flask, Flask-SocketIO/eventlet
- SQLite for lightweight persistence and history tracking
- Vanilla JS (ES modules), Socket.IO client, Service Worker + Cache API
- Pytest for unit/integration coverage

## Quickstart

```bash
git clone <repo>
cd v-lkan_25_11_19
bash setup.sh          # creates .venv, installs deps, runs pytest
source .venv/bin/activate
python app.py          # launches at http://localhost:5000
```

Alternatively, run the pipeline manually:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest
python app.py
```

### Docker

```bash
docker build -t pulse-events .
docker run -p 5000:5000 pulse-events
```

## API Reference

| Endpoint | Method | Description |
| --- | --- | --- |
| `/api/events` | GET | List events with optional `search`, `date`, `category`, `type` filters |
| `/api/events/<id>` | GET | Detailed event payload plus history and registrations |
| `/api/events` | POST | Create a new event (JSON body, see `createEventForm`) |
| `/api/events/<id>/register` | POST | Register a participant (`name`, `email`) |
| `/api/events/<id>/history` | GET | Changelog entries for an event |
| `/api/metrics` | GET | Aggregate counts for hero KPIs |

WebSocket channel: `registration_update` broadcasts `{ eventId, message, registeredCount, remainingSeats }`.

## Testing

Run `bash run_test.sh` (installs deps then runs pytest) or `pytest` directly after activating the virtual environment. Tests cover filtering, event creation, registration edge cases, and metrics integrity.

## Offline + UX Notes

- Service worker caches the application shell and API payloads (network-first strategy) so previously viewed events remain accessible.
- Recently viewed events persist in `localStorage`, enabling history tracking even without connectivity.
- Live notifications surface WebSocket events inside the dashboard and as toast overlays.

## Project Structure

See `project_structure.txt` for a generated tree of important files. Key folders:

- `event_manager/` – Flask factory, SQLite helpers, API blueprints.
- `templates/`, `static/` – Responsive UI with gradients, service worker, JS controllers.
- `tests/` – Pytest suite with fixtures and API coverage.
- `setup.sh`, `run_test.sh`, `Dockerfile` – Automation + deployment essentials.

## Troubleshooting

- **Missing Python** – Verify Python 3.11+ is installed and available on PATH before running scripts.
- **Ports** – The app listens on `5000`. Change via `PORT` env variable when running `python app.py`.
- **WebSocket errors** – Ensure `eventlet` is installed and not blocked by proxies/firewalls. Use HTTPS when serving through reverse proxies.
