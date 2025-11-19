from datetime import datetime
from typing import List, Optional
import json
from pathlib import Path
from pydantic import BaseModel, EmailStr

from fastapi import FastAPI, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect, status, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from .db import Base, engine, get_db
from .models import Event, Registration
from .schemas import EventCreate, Event as EventSchema
from .utils import compute_event_status, compute_remaining_seats
from .websocket_manager import ConnectionManager

BASE_DIR = Path(__file__).resolve().parent
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Event Management Web Application")

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
manager = ConnectionManager()


class RegistrationRequest(BaseModel):
    name: str
    email: EmailStr


# ------------------------- Helpers -------------------------

def event_to_schema(event: Event) -> EventSchema:
    return EventSchema(
        id=event.id,
        title=event.title,
        description=event.description,
        location=event.location,
        category=event.category,
        type=event.type,
        start_time=event.start_time,
        end_time=event.end_time,
        capacity=event.capacity,
        created_at=event.created_at,
        registered_count=len(event.registrations),
        remaining_seats=compute_remaining_seats(event),
        status=compute_event_status(event),
    )


# ------------------------- HTML Views -------------------------

@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    events = db.query(Event).order_by(Event.start_time.asc()).all()
    mapped = [event_to_schema(e) for e in events]
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "events": mapped, "events_json": json.dumps([e.dict() for e in mapped], default=str)},
    )


@app.get("/service-worker.js", include_in_schema=False)
def service_worker_proxy():
    return FileResponse(BASE_DIR / "static" / "sw.js", media_type="application/javascript")


@app.get("/events/{event_id}", response_class=HTMLResponse)
def event_detail_view(event_id: int, request: Request, db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    event_schema = event_to_schema(event)
    return templates.TemplateResponse(
        "event_detail.html",
        {
            "request": request,
            "event": event_schema,
            "event_json": json.dumps(event_schema.dict(), default=str),
        },
    )


@app.get("/create", response_class=HTMLResponse)
def create_event_view(request: Request):
    return templates.TemplateResponse("create_event.html", {"request": request})


# ------------------------- API -------------------------

@app.get("/api/events", response_model=List[EventSchema])
def list_events(
    db: Session = Depends(get_db),
    category: Optional[str] = None,
    type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
):
    q = db.query(Event)
    if category:
        q = q.filter(Event.category == category)
    if type:
        q = q.filter(Event.type == type)
    if start_date:
        q = q.filter(Event.start_time >= start_date)
    if end_date:
        q = q.filter(Event.start_time <= end_date)
    events = q.order_by(Event.start_time.asc()).all()
    return [event_to_schema(e) for e in events]


@app.get("/api/events/{event_id}", response_model=EventSchema)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event_to_schema(event)


@app.post("/api/events", response_model=EventSchema, status_code=status.HTTP_201_CREATED)
def create_event(payload: EventCreate, db: Session = Depends(get_db)):
    if payload.end_time <= payload.start_time:
        raise HTTPException(status_code=400, detail="end_time must be after start_time")
    event = Event(**payload.dict())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event_to_schema(event)


@app.post("/api/events/{event_id}/register", response_model=dict)
def register_for_event(event_id: int, payload: RegistrationRequest, bg: BackgroundTasks, db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if compute_event_status(event) == "ended":
        raise HTTPException(status_code=400, detail="Event has ended")
    remaining = compute_remaining_seats(event)
    if remaining <= 0:
        raise HTTPException(status_code=400, detail="Event is full")
    # Avoid duplicate registrations by email for same event
    existing = (
        db.query(Registration)
        .filter(Registration.event_id == event_id, Registration.email == payload.email)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered for this event")

    reg = Registration(event_id=event_id, name=payload.name, email=payload.email)
    db.add(reg)
    db.commit()
    db.refresh(reg)
    db.refresh(event)

    # Broadcast registration event
    bg.add_task(
        manager.broadcast,
        {
            "type": "registration",
            "event_id": event.id,
            "event_title": event.title,
            "registered_count": len(event.registrations),
            "remaining_seats": compute_remaining_seats(event),
        },
    )

    return {
        "message": "Registered successfully",
        "registration": {
            "id": reg.id,
            "name": reg.name,
            "email": reg.email,
            "event_id": reg.event_id,
            "created_at": reg.created_at,
        },
        "registered_count": len(event.registrations),
        "remaining_seats": compute_remaining_seats(event),
    }


# ------------------------- WebSocket -------------------------

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Expecting optional pings/messages; echo or ignore
            msg = await websocket.receive_text()
            if msg:
                await websocket.send_text("ack")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)


# ------------------------- Health -------------------------

@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.utcnow()}
