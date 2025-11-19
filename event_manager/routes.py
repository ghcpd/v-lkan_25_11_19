from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from flask import (
    Blueprint,
    current_app,
    jsonify,
    render_template,
    request,
    send_from_directory,
)

from . import socketio
from .db import get_db, log_history

EVENT_DURATION_HOURS = 2

api_bp = Blueprint("api", __name__)
main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home() -> str:
    return render_template("index.html")


@main_bp.route("/service-worker.js")
def service_worker() -> Any:
    # Service workers must be served from the root scope
    return send_from_directory(
        current_app.static_folder, "service-worker.js", mimetype="application/javascript"
    )


def _serialize_event(row: Any) -> dict[str, Any]:
    event_datetime = datetime.fromisoformat(f"{row['event_date']}T{row['start_time']}")
    end_datetime = event_datetime + timedelta(hours=EVENT_DURATION_HOURS)
    now = datetime.utcnow()
    status = "upcoming"
    if now >= end_datetime:
        status = "completed"
    elif event_datetime <= now < end_datetime:
        status = "live"

    registered_count = row["capacity"] - row["remaining_seats"]

    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "category": row["category"],
        "eventType": row["event_type"],
        "eventDate": row["event_date"],
        "startTime": row["start_time"],
        "location": row["location"],
        "capacity": row["capacity"],
        "remainingSeats": row["remaining_seats"],
        "registeredCount": registered_count,
        "status": status,
        "statusColor": row["status_color"],
        "isFull": row["remaining_seats"] <= 0,
        "createdAt": row["created_at"],
    }


def _fetch_event(event_id: int):
    db = get_db()
    event = db.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    if event is None:
        return None
    return event


@api_bp.get("/events")
def list_events():
    db = get_db()
    filters: list[str] = []
    params: list[Any] = []

    search = request.args.get("search")
    if search:
        filters.append("(title LIKE ? OR location LIKE ?)")
        like = f"%{search}%"
        params.extend([like, like])

    event_date = request.args.get("date")
    if event_date:
        filters.append("event_date = ?")
        params.append(event_date)

    category = request.args.get("category")
    if category:
        filters.append("category = ?")
        params.append(category)

    event_type = request.args.get("type")
    if event_type:
        filters.append("event_type = ?")
        params.append(event_type)

    query = "SELECT * FROM events"
    if filters:
        query += " WHERE " + " AND ".join(filters)
    query += " ORDER BY event_date ASC, start_time ASC"

    rows = db.execute(query, params).fetchall()
    data = [_serialize_event(row) for row in rows]
    return jsonify(data)


@api_bp.get("/events/<int:event_id>")
def read_event(event_id: int):
    event = _fetch_event(event_id)
    if event is None:
        return jsonify({"error": "Event not found"}), 404

    db = get_db()
    history_rows = db.execute(
        "SELECT action, created_at FROM event_history WHERE event_id = ? ORDER BY created_at DESC",
        (event_id,),
    ).fetchall()
    history = [
        {"action": row["action"], "createdAt": row["created_at"]} for row in history_rows
    ]

    registrations = db.execute(
        "SELECT attendee_name, attendee_email, registered_at FROM registrations WHERE event_id = ? ORDER BY registered_at DESC",
        (event_id,),
    ).fetchall()

    payload = _serialize_event(event)
    payload["registrations"] = [
        {
            "name": row["attendee_name"],
            "email": row["attendee_email"],
            "registeredAt": row["registered_at"],
        }
        for row in registrations
    ]
    payload["history"] = history
    return jsonify(payload)


@api_bp.post("/events")
def create_event():
    data = request.get_json(force=True) or {}
    required = [
        "title",
        "description",
        "category",
        "eventType",
        "eventDate",
        "startTime",
        "location",
        "capacity",
    ]
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    try:
        capacity = int(data["capacity"])
    except (ValueError, TypeError):
        return jsonify({"error": "Capacity must be a number"}), 400

    event_date = data["eventDate"]
    start_time = data["startTime"]
    # Validate formats
    try:
        datetime.fromisoformat(event_date)
        datetime.strptime(start_time, "%H:%M")
    except ValueError:
        return jsonify({"error": "Invalid date or time format"}), 400

    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO events (
            title, description, category, event_type,
            event_date, start_time, location,
            capacity, remaining_seats, status_color, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["title"],
            data["description"],
            data["category"],
            data.get("eventType", "In-Person"),
            event_date,
            start_time,
            data["location"],
            capacity,
            capacity,
            data.get("statusColor", "#6C63FF"),
            datetime.utcnow().isoformat(),
        ),
    )
    event_id = cursor.lastrowid
    log_history(db, event_id, "Event created by user")
    db.commit()

    created = db.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    return jsonify(_serialize_event(created)), 201


@api_bp.post("/events/<int:event_id>/register")
def register_for_event(event_id: int):
    event = _fetch_event(event_id)
    if event is None:
        return jsonify({"error": "Event not found"}), 404

    payload = request.get_json(force=True) or {}
    name = payload.get("name", "").strip()
    email = payload.get("email", "").strip().lower()

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    event_datetime = datetime.fromisoformat(
        f"{event['event_date']}T{event['start_time']}"
    )
    if datetime.utcnow() >= event_datetime + timedelta(hours=EVENT_DURATION_HOURS):
        return jsonify({"error": "Event has already finished"}), 400
    if event["remaining_seats"] <= 0:
        return jsonify({"error": "Event is fully booked"}), 400

    db = get_db()
    db.execute(
        """
        INSERT INTO registrations (event_id, attendee_name, attendee_email, registered_at)
        VALUES (?, ?, ?, ?)
        """,
        (event_id, name, email, datetime.utcnow().isoformat()),
    )
    db.execute(
        "UPDATE events SET remaining_seats = remaining_seats - 1 WHERE id = ?", (event_id,)
    )
    log_history(db, event_id, f"{name} registered")
    db.commit()

    updated_event = db.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    serialized = _serialize_event(updated_event)
    socketio.emit(
        "registration_update",
        {
            "eventId": event_id,
            "title": event["title"],
            "message": f"{name} just registered",
            "registeredCount": serialized["registeredCount"],
            "remainingSeats": serialized["remainingSeats"],
        },
    )
    return jsonify({"status": "registered", "event": serialized})


@api_bp.get("/events/<int:event_id>/history")
def event_history(event_id: int):
    event = _fetch_event(event_id)
    if event is None:
        return jsonify({"error": "Event not found"}), 404
    db = get_db()
    rows = db.execute(
        "SELECT action, created_at FROM event_history WHERE event_id = ? ORDER BY created_at DESC",
        (event_id,),
    ).fetchall()
    history = [
        {"action": row["action"], "createdAt": row["created_at"]} for row in rows
    ]
    return jsonify({"eventId": event_id, "history": history})


@api_bp.get("/metrics")
def metrics():
    db = get_db()
    today = datetime.utcnow().date().isoformat()
    upcoming = db.execute(
        "SELECT COUNT(*) FROM events WHERE event_date >= ?", (today,)
    ).fetchone()[0]
    open_seats = db.execute("SELECT SUM(remaining_seats) FROM events").fetchone()[0] or 0
    today_reg = (
        db.execute(
            "SELECT COUNT(*) FROM registrations WHERE date(registered_at) = date(?)",
            (datetime.utcnow().isoformat(),),
        ).fetchone()[0]
    )
    return jsonify(
        {"upcomingEvents": upcoming, "openSeats": open_seats, "registrationsToday": today_reg}
    )
