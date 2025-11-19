from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from .db import SessionLocal, engine
from . import models
from datetime import datetime
import asyncio
from typing import List

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title='Event Management App')

templates = Jinja2Templates(directory='app/templates')
app.mount('/static', StaticFiles(directory='app/static'), name='static')

# Simple in-memory websocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    async def broadcast(self, message: dict):
        to_remove = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                to_remove.append(connection)
        for c in to_remove:
            self.disconnect(c)

manager = ConnectionManager()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Utility functions
def get_status(event: models.Event):
    now = datetime.utcnow()
    if event.end_time and event.end_time <= now:
        return 'ended'
    if event.start_time and event.start_time <= now <= event.end_time:
        return 'ongoing'
    return 'upcoming'

@app.on_event('startup')
def startup_event():
    # Seed sample data if none present
    db = SessionLocal()
    try:
        events = db.query(models.Event).count()
        if events == 0:
            from datetime import timedelta
            from datetime import timedelta
            now = datetime.utcnow()
            e1 = models.Event(
                title='Design Summit 2026',
                description='A summit for design enthusiasts with industry experts.',
                category='Design',
                type='Offline',
                location='Conference Hall A',
                start_time=now - timedelta(hours=1),
                end_time=now + timedelta(hours=2),
                capacity=50
            )
            e2 = models.Event(
                title='AI for Everyone',
                description='Introductory workshop on AI.',
                category='Technology',
                type='Online',
                location='Zoom',
                start_time=now - timedelta(days=1),
                end_time=now + timedelta(days=1),
                capacity=200
            )
            e3 = models.Event(
                title='Python Testing Workshop',
                description='A hands-on workshop about testing with pytest.',
                category='Education',
                type='Online',
                location='Zoom',
                start_time=now + timedelta(days=1),
                end_time=now + timedelta(days=1, hours=3),
                capacity=30
            )
            db.add_all([e1,e2,e3])
            db.commit()
    finally:
        db.close()

@app.get('/', response_class=HTMLResponse)
async def index(request: Request, db: Session = Depends(get_db)):
    events = db.query(models.Event).all()
    # map extra fields
    events_data = []
    for e in events:
        registered = db.query(models.Registration).filter(models.Registration.event_id==e.id).count()
        remaining = max(0, e.capacity - registered)
        events_data.append({
            'id': e.id,
            'title': e.title,
            'description': e.description,
            'category': e.category,
            'type': e.type,
            'location': e.location,
            'start_time': e.start_time.isoformat() if e.start_time else None,
            'end_time': e.end_time.isoformat() if e.end_time else None,
            'capacity': e.capacity,
            'registered': registered,
            'remaining': remaining,
            'status': get_status(e)
        })
    return templates.TemplateResponse('index.html', {'request': request, 'events': events_data})

@app.get('/events/{event_id}', response_class=HTMLResponse)
async def event_detail(request: Request, event_id: int, db: Session = Depends(get_db)):
    e = db.query(models.Event).filter(models.Event.id==event_id).first()
    if not e:
        raise HTTPException(status_code=404, detail='Event not found')
    registered = db.query(models.Registration).filter(models.Registration.event_id==e.id).count()
    remaining = max(0, e.capacity - registered)
    data = {
        'id': e.id,
        'title': e.title,
        'description': e.description,
        'category': e.category,
        'type': e.type,
        'location': e.location,
        'start_time': e.start_time.isoformat() if e.start_time else None,
        'end_time': e.end_time.isoformat() if e.end_time else None,
        'capacity': e.capacity,
        'registered': registered,
        'remaining': remaining,
        'status': get_status(e)
    }
    return templates.TemplateResponse('event.html', {'request': request, 'event': data})

@app.get('/api/events')
def api_events(date: str = None, category: str = None, type: str = None, db: Session = Depends(get_db)):
    q = db.query(models.Event)
    if category:
        q = q.filter(models.Event.category == category)
    if type:
        q = q.filter(models.Event.type == type)
    events = q.all()
    data = []
    for e in events:
        registered = db.query(models.Registration).filter(models.Registration.event_id==e.id).count()
        remaining = max(0, e.capacity - registered)
        data.append({
            'id': e.id,
            'title': e.title,
            'description': e.description,
            'category': e.category,
            'type': e.type,
            'location': e.location,
            'start_time': e.start_time.isoformat() if e.start_time else None,
            'end_time': e.end_time.isoformat() if e.end_time else None,
            'capacity': e.capacity,
            'registered': registered,
            'remaining': remaining,
            'status': get_status(e)
        })
    return JSONResponse(data)

@app.get('/api/events/{event_id}')
def api_event_detail(event_id: int, db: Session = Depends(get_db)):
    e = db.query(models.Event).filter(models.Event.id==event_id).first()
    if not e:
        raise HTTPException(status_code=404, detail='Event not found')
    registered = db.query(models.Registration).filter(models.Registration.event_id==e.id).count()
    remaining = max(0, e.capacity - registered)
    return JSONResponse({
            'id': e.id,
            'title': e.title,
            'description': e.description,
            'category': e.category,
            'type': e.type,
            'location': e.location,
            'start_time': e.start_time.isoformat() if e.start_time else None,
            'end_time': e.end_time.isoformat() if e.end_time else None,
            'capacity': e.capacity,
            'registered': registered,
            'remaining': remaining,
            'status': get_status(e)
    })

@app.post('/api/events/{event_id}/register')
def register_event(event_id: int, name: str = Form(...), email: str = Form(...), db: Session = Depends(get_db)):
    e = db.query(models.Event).filter(models.Event.id==event_id).first()
    if not e:
        raise HTTPException(status_code=404, detail='Event not found')
    # check capacity and status
    registered = db.query(models.Registration).filter(models.Registration.event_id==e.id).count()
    if e.capacity is not None and registered >= e.capacity:
        raise HTTPException(status_code=400, detail='Event is full')
    if get_status(e) == 'ended':
        raise HTTPException(status_code=400, detail='Event has ended')
    reg = models.Registration(event_id=event_id, name=name, email=email)
    db.add(reg)
    db.commit()
    db.refresh(reg)
    # updated counts
    registered = db.query(models.Registration).filter(models.Registration.event_id==e.id).count()
    remaining = max(0, e.capacity - registered)
    message = {
        'type': 'registration',
        'event_id': e.id,
        'event_title': e.title,
        'registered': registered,
        'remaining': remaining,
        'name': name
    }
    # broadcast to websocket clients
    # schedule a broadcast; compatible with sync test client
    def schedule_broadcast(msg):
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(manager.broadcast(msg))
        except RuntimeError:
            # no running loop (e.g., sync test client), run in new thread
            import threading
            def runner():
                import asyncio as _asyncio
                _asyncio.run(manager.broadcast(msg))
            threading.Thread(target=runner, daemon=True).start()
    schedule_broadcast(message)
    return JSONResponse({'status':'ok','message':'Registered','registered': registered, 'remaining': remaining})

@app.get('/api/events/{event_id}/history')
def registration_history(event_id: int, db: Session = Depends(get_db)):
    regs = db.query(models.Registration).filter(models.Registration.event_id==event_id).order_by(models.Registration.created_at.desc()).limit(100).all()
    data = [{'name': r.name, 'email': r.email, 'created_at': r.created_at.isoformat()} for r in regs]
    return JSONResponse(data)

@app.websocket('/ws')
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # client can send pings; ignore
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Simple API to create events (admin, for testing only)
@app.post('/api/events/create')
def create_event(title: str = Form(...), description: str = Form(''), category: str = Form('General'), type: str = Form('Online'), location: str = Form('Online'), start_time: str = Form(None), end_time: str = Form(None), capacity: int = Form(100), db: Session = Depends(get_db)):
    from dateutil import parser
    st = parser.parse(start_time) if start_time else None
    et = parser.parse(end_time) if end_time else None
    e = models.Event(title=title, description=description, category=category, type=type, location=location, start_time=st, end_time=et, capacity=capacity)
    db.add(e)
    db.commit()
    db.refresh(e)
    return JSONResponse({'id': e.id, 'title': e.title})
