"""
Event Management System - Backend API
Provides REST endpoints and WebSocket support for event management
"""
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from datetime import datetime, timedelta
import json
import os
from pathlib import Path

app = Flask(__name__, static_folder='../frontend', static_url_path='')
app.config['SECRET_KEY'] = 'event-management-secret-key-2025'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Data storage (in-memory for demo, can be replaced with database)
events = [
    {
        'id': 1,
        'title': 'Tech Innovation Summit 2025',
        'description': 'Join industry leaders to explore cutting-edge technologies, AI innovations, and the future of digital transformation.',
        'date': (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
        'time': '09:00 AM',
        'location': 'San Francisco Convention Center',
        'category': 'Technology',
        'type': 'Conference',
        'totalSeats': 500,
        'registeredUsers': 342,
        'imageUrl': 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=800'
    },
    {
        'id': 2,
        'title': 'Web Development Bootcamp',
        'description': 'Intensive hands-on workshop covering React, Node.js, and modern web development practices.',
        'date': (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d'),
        'time': '10:00 AM',
        'location': 'Online',
        'category': 'Technology',
        'type': 'Workshop',
        'totalSeats': 100,
        'registeredUsers': 87,
        'imageUrl': 'https://images.unsplash.com/photo-1517694712202-14dd9538aa97?w=800'
    },
    {
        'id': 3,
        'title': 'Digital Marketing Masterclass',
        'description': 'Learn advanced SEO, social media strategies, and content marketing from industry experts.',
        'date': (datetime.now() + timedelta(days=21)).strftime('%Y-%m-%d'),
        'time': '02:00 PM',
        'location': 'New York Business Hub',
        'category': 'Business',
        'type': 'Seminar',
        'totalSeats': 200,
        'registeredUsers': 156,
        'imageUrl': 'https://images.unsplash.com/photo-1432888622747-4eb9a8f2c293?w=800'
    },
    {
        'id': 4,
        'title': 'AI & Machine Learning Expo',
        'description': 'Discover the latest in artificial intelligence, machine learning models, and practical applications.',
        'date': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
        'time': '11:00 AM',
        'location': 'Boston Tech Center',
        'category': 'Technology',
        'type': 'Conference',
        'totalSeats': 800,
        'registeredUsers': 623,
        'imageUrl': 'https://images.unsplash.com/photo-1677442136019-21780ecad995?w=800'
    },
    {
        'id': 5,
        'title': 'Design Thinking Workshop',
        'description': 'Interactive session on user-centered design, prototyping, and creative problem-solving.',
        'date': (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d'),
        'time': '01:00 PM',
        'location': 'Seattle Design Studio',
        'category': 'Design',
        'type': 'Workshop',
        'totalSeats': 50,
        'registeredUsers': 38,
        'imageUrl': 'https://images.unsplash.com/photo-1558403194-611308249627?w=800'
    },
    {
        'id': 6,
        'title': 'Startup Pitch Competition',
        'description': 'Watch innovative startups pitch to investors and compete for funding opportunities.',
        'date': (datetime.now() + timedelta(days=45)).strftime('%Y-%m-%d'),
        'time': '03:00 PM',
        'location': 'Austin Startup Hub',
        'category': 'Business',
        'type': 'Competition',
        'totalSeats': 300,
        'registeredUsers': 189,
        'imageUrl': 'https://images.unsplash.com/photo-1559136555-9303baea8ebd?w=800'
    }
]

registrations = []

@app.route('/')
def index():
    """Serve the main application"""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/api/events', methods=['GET'])
def get_events():
    """Get all events with optional filtering"""
    category = request.args.get('category')
    event_type = request.args.get('type')
    search = request.args.get('search', '').lower()
    
    filtered_events = events
    
    if category:
        filtered_events = [e for e in filtered_events if e['category'] == category]
    
    if event_type:
        filtered_events = [e for e in filtered_events if e['type'] == event_type]
    
    if search:
        filtered_events = [e for e in filtered_events 
                          if search in e['title'].lower() or 
                          search in e['description'].lower()]
    
    # Calculate remaining seats and status
    for event in filtered_events:
        event['remainingSeats'] = event['totalSeats'] - event['registeredUsers']
        event['status'] = get_event_status(event)
    
    return jsonify(filtered_events)

@app.route('/api/events/<int:event_id>', methods=['GET'])
def get_event(event_id):
    """Get a specific event by ID"""
    event = next((e for e in events if e['id'] == event_id), None)
    
    if not event:
        return jsonify({'error': 'Event not found'}), 404
    
    event['remainingSeats'] = event['totalSeats'] - event['registeredUsers']
    event['status'] = get_event_status(event)
    
    return jsonify(event)

@app.route('/api/events', methods=['POST'])
def create_event():
    """Create a new event"""
    data = request.json
    
    new_event = {
        'id': max([e['id'] for e in events]) + 1 if events else 1,
        'title': data.get('title'),
        'description': data.get('description'),
        'date': data.get('date'),
        'time': data.get('time'),
        'location': data.get('location'),
        'category': data.get('category'),
        'type': data.get('type'),
        'totalSeats': data.get('totalSeats', 100),
        'registeredUsers': 0,
        'imageUrl': data.get('imageUrl', 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=800')
    }
    
    events.append(new_event)
    
    # Notify all connected clients
    try:
        socketio.emit('event_created', new_event)
    except:
        pass  # Emit fails in test mode without active connections
    
    return jsonify(new_event), 201

@app.route('/api/register', methods=['POST'])
def register_for_event():
    """Register a user for an event"""
    data = request.json
    event_id = data.get('eventId')
    user_name = data.get('name')
    user_email = data.get('email')
    
    if not all([event_id, user_name, user_email]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    event = next((e for e in events if e['id'] == event_id), None)
    
    if not event:
        return jsonify({'error': 'Event not found'}), 404
    
    # Check if seats are available
    remaining_seats = event['totalSeats'] - event['registeredUsers']
    if remaining_seats <= 0:
        return jsonify({'error': 'No seats available'}), 400
    
    # Check if already registered
    existing = next((r for r in registrations 
                    if r['eventId'] == event_id and r['email'] == user_email), None)
    
    if existing:
        return jsonify({'error': 'Already registered for this event'}), 400
    
    # Create registration
    registration = {
        'id': len(registrations) + 1,
        'eventId': event_id,
        'name': user_name,
        'email': user_email,
        'timestamp': datetime.now().isoformat()
    }
    
    registrations.append(registration)
    event['registeredUsers'] += 1
    
    # Broadcast update to all connected clients
    try:
        socketio.emit('registration_update', {
            'eventId': event_id,
            'registeredUsers': event['registeredUsers'],
            'remainingSeats': event['totalSeats'] - event['registeredUsers'],
            'userName': user_name
        })
    except:
        pass  # Emit fails in test mode without active connections
    
    return jsonify({
        'success': True,
        'registration': registration,
        'event': event
    }), 201

@app.route('/api/registrations/<email>', methods=['GET'])
def get_user_registrations(email):
    """Get all registrations for a user"""
    user_registrations = [r for r in registrations if r['email'] == email]
    
    # Enrich with event details
    enriched = []
    for reg in user_registrations:
        event = next((e for e in events if e['id'] == reg['eventId']), None)
        if event:
            enriched.append({
                **reg,
                'event': event
            })
    
    return jsonify(enriched)

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all unique categories"""
    categories = list(set(e['category'] for e in events))
    return jsonify(categories)

@app.route('/api/types', methods=['GET'])
def get_types():
    """Get all unique event types"""
    types = list(set(e['type'] for e in events))
    return jsonify(types)

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    return jsonify({
        'totalEvents': len(events),
        'totalRegistrations': len(registrations),
        'totalSeats': sum(e['totalSeats'] for e in events),
        'occupiedSeats': sum(e['registeredUsers'] for e in events)
    })

def get_event_status(event):
    """Determine event status based on date and availability"""
    try:
        event_date = datetime.strptime(event['date'], '%Y-%m-%d')
        today = datetime.now()
        
        if event_date.date() < today.date():
            return 'completed'
        elif event['registeredUsers'] >= event['totalSeats']:
            return 'full'
        elif event_date.date() == today.date():
            return 'today'
        else:
            return 'upcoming'
    except:
        return 'upcoming'

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    emit('connection_response', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')

@socketio.on('ping')
def handle_ping():
    """Handle ping from client"""
    emit('pong', {'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
