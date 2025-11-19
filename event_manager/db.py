from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta
from typing import Any

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    event_type TEXT NOT NULL,
    event_date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    location TEXT NOT NULL,
    capacity INTEGER NOT NULL,
    remaining_seats INTEGER NOT NULL,
    status_color TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL,
    attendee_name TEXT NOT NULL,
    attendee_email TEXT NOT NULL,
    registered_at TEXT NOT NULL,
    FOREIGN KEY(event_id) REFERENCES events(id)
);

CREATE TABLE IF NOT EXISTS event_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL,
    action TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY(event_id) REFERENCES events(id)
);
"""

SAMPLE_EVENTS = [
    {
        "title": "Design Systems Summit",
        "description": "Deep dive into scalable design systems, tokens, and accessible UI libraries.",
        "category": "Design",
        "event_type": "Virtual",
        "event_date": (datetime.utcnow() + timedelta(days=2)).date().isoformat(),
        "start_time": "15:00",
        "location": "Online Studio",
        "capacity": 120,
        "status_color": "#6C63FF",
    },
    {
        "title": "Future of Mobility Expo",
        "description": "Showcase of electric vehicles, micro-mobility, and smart city transport pilots.",
        "category": "Technology",
        "event_type": "Hybrid",
        "event_date": (datetime.utcnow() + timedelta(days=5)).date().isoformat(),
        "start_time": "10:00",
        "location": "Innovation Harbor, Seattle",
        "capacity": 80,
        "status_color": "#FF6584",
    },
    {
        "title": "Community Impact Lab",
        "description": "Hands-on workshop for non-profits to co-create high-impact social programs.",
        "category": "Community",
        "event_type": "In-Person",
        "event_date": (datetime.utcnow() - timedelta(days=1)).date().isoformat(),
        "start_time": "09:00",
        "location": "Civic Hall, Austin",
        "capacity": 60,
        "status_color": "#20D5B7",
    },
]


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_: Any | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = get_db()
    db.executescript(SCHEMA)
    db.commit()


def log_history(db: sqlite3.Connection, event_id: int, action: str) -> None:
    db.execute(
        "INSERT INTO event_history (event_id, action, created_at) VALUES (?, ?, ?)",
        (event_id, action, datetime.utcnow().isoformat()),
    )


def seed_events(db: sqlite3.Connection, *, force: bool = False) -> None:
    count = db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    if count > 0 and not force:
        return

    if force:
        db.execute("DELETE FROM registrations")
        db.execute("DELETE FROM event_history")
        db.execute("DELETE FROM events")

    for event in SAMPLE_EVENTS:
        db.execute(
            """
            INSERT INTO events (
                title, description, category, event_type,
                event_date, start_time, location,
                capacity, remaining_seats, status_color, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event["title"],
                event["description"],
                event["category"],
                event["event_type"],
                event["event_date"],
                event["start_time"],
                event["location"],
                event["capacity"],
                event["capacity"],
                event["status_color"],
                datetime.utcnow().isoformat(),
            ),
        )
        event_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        log_history(db, event_id, "Event created")
    db.commit()


def init_app(app) -> None:
    app.teardown_appcontext(close_db)

    @app.cli.command("init-db")
    def _command_init_db() -> None:
        init_db()
        seed_events(get_db(), force=True)
        current_app.logger.info("Database initialized.")

    with app.app_context():
        init_db()
        seed_events(get_db())
