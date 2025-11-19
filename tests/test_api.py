"""
Unit Tests for Event Management System Backend
Tests all API endpoints and business logic
"""
import pytest
import json
import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app import app, events, registrations

@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture(autouse=True)
def reset_data():
    """Reset data before each test"""
    # Reset events to initial state
    global events, registrations
    events.clear()
    registrations.clear()
    
    # Add sample events
    events.extend([
        {
            'id': 1,
            'title': 'Test Event 1',
            'description': 'Test description 1',
            'date': (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
            'time': '09:00 AM',
            'location': 'Test Location 1',
            'category': 'Technology',
            'type': 'Conference',
            'totalSeats': 100,
            'registeredUsers': 50,
            'imageUrl': 'https://example.com/image1.jpg'
        },
        {
            'id': 2,
            'title': 'Test Event 2',
            'description': 'Test description 2',
            'date': (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d'),
            'time': '10:00 AM',
            'location': 'Test Location 2',
            'category': 'Business',
            'type': 'Workshop',
            'totalSeats': 50,
            'registeredUsers': 48,
            'imageUrl': 'https://example.com/image2.jpg'
        }
    ])


class TestEventEndpoints:
    """Test event-related endpoints"""
    
    def test_get_all_events(self, client):
        """Test getting all events"""
        response = client.get('/api/events')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) == 2
        assert 'remainingSeats' in data[0]
        assert 'status' in data[0]
    
    def test_get_single_event(self, client):
        """Test getting a single event by ID"""
        response = client.get('/api/events/1')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['id'] == 1
        assert data['title'] == 'Test Event 1'
        assert data['remainingSeats'] == 50
    
    def test_get_nonexistent_event(self, client):
        """Test getting an event that doesn't exist"""
        response = client.get('/api/events/999')
        assert response.status_code == 404
        
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_filter_events_by_category(self, client):
        """Test filtering events by category"""
        response = client.get('/api/events?category=Technology')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) == 1
        assert data[0]['category'] == 'Technology'
    
    def test_filter_events_by_type(self, client):
        """Test filtering events by type"""
        response = client.get('/api/events?type=Workshop')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) == 1
        assert data[0]['type'] == 'Workshop'
    
    def test_search_events(self, client):
        """Test searching events"""
        response = client.get('/api/events?search=Event 1')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) == 1
        assert 'Event 1' in data[0]['title']
    
    def test_create_event(self, client):
        """Test creating a new event"""
        new_event = {
            'title': 'New Test Event',
            'description': 'New test description',
            'date': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
            'time': '02:00 PM',
            'location': 'New Location',
            'category': 'Design',
            'type': 'Seminar',
            'totalSeats': 75
        }
        
        response = client.post('/api/events',
                              data=json.dumps(new_event),
                              content_type='application/json')
        assert response.status_code == 201
        
        data = json.loads(response.data)
        assert data['title'] == 'New Test Event'
        assert data['id'] == 3
        assert data['registeredUsers'] == 0


class TestRegistrationEndpoints:
    """Test registration-related endpoints"""
    
    def test_successful_registration(self, client):
        """Test successful event registration"""
        registration_data = {
            'eventId': 1,
            'name': 'John Doe',
            'email': 'john@example.com'
        }
        
        response = client.post('/api/register',
                              data=json.dumps(registration_data),
                              content_type='application/json')
        assert response.status_code == 201
        
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['registration']['name'] == 'John Doe'
        assert data['event']['registeredUsers'] == 51
    
    def test_registration_missing_fields(self, client):
        """Test registration with missing fields"""
        registration_data = {
            'eventId': 1,
            'name': 'John Doe'
            # Missing email
        }
        
        response = client.post('/api/register',
                              data=json.dumps(registration_data),
                              content_type='application/json')
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_registration_nonexistent_event(self, client):
        """Test registration for non-existent event"""
        registration_data = {
            'eventId': 999,
            'name': 'John Doe',
            'email': 'john@example.com'
        }
        
        response = client.post('/api/register',
                              data=json.dumps(registration_data),
                              content_type='application/json')
        assert response.status_code == 404
    
    def test_registration_full_event(self, client):
        """Test registration for a full event"""
        # Make event full
        events[1]['registeredUsers'] = events[1]['totalSeats']
        
        registration_data = {
            'eventId': 2,
            'name': 'John Doe',
            'email': 'john@example.com'
        }
        
        response = client.post('/api/register',
                              data=json.dumps(registration_data),
                              content_type='application/json')
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert 'No seats available' in data['error']
    
    def test_duplicate_registration(self, client):
        """Test duplicate registration prevention"""
        registration_data = {
            'eventId': 1,
            'name': 'John Doe',
            'email': 'john@example.com'
        }
        
        # First registration
        client.post('/api/register',
                   data=json.dumps(registration_data),
                   content_type='application/json')
        
        # Attempt duplicate registration
        response = client.post('/api/register',
                              data=json.dumps(registration_data),
                              content_type='application/json')
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert 'Already registered' in data['error']
    
    def test_get_user_registrations(self, client):
        """Test getting user's registrations"""
        # Register for events
        registrations_data = [
            {'eventId': 1, 'name': 'John Doe', 'email': 'john@example.com'},
            {'eventId': 2, 'name': 'John Doe', 'email': 'john@example.com'}
        ]
        
        for reg_data in registrations_data:
            client.post('/api/register',
                       data=json.dumps(reg_data),
                       content_type='application/json')
        
        # Get registrations
        response = client.get('/api/registrations/john@example.com')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) == 2
        assert 'event' in data[0]
    
    def test_get_registrations_no_results(self, client):
        """Test getting registrations for user with none"""
        response = client.get('/api/registrations/nobody@example.com')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) == 0


class TestUtilityEndpoints:
    """Test utility endpoints"""
    
    def test_get_categories(self, client):
        """Test getting all categories"""
        response = client.get('/api/categories')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'Technology' in data
        assert 'Business' in data
    
    def test_get_types(self, client):
        """Test getting all event types"""
        response = client.get('/api/types')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'Conference' in data
        assert 'Workshop' in data
    
    def test_get_stats(self, client):
        """Test getting system statistics"""
        response = client.get('/api/stats')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['totalEvents'] == 2
        assert data['totalSeats'] == 150
        assert data['occupiedSeats'] == 98


class TestEventStatus:
    """Test event status calculation"""
    
    def test_upcoming_event_status(self, client):
        """Test status for upcoming event"""
        response = client.get('/api/events/1')
        data = json.loads(response.data)
        assert data['status'] == 'upcoming'
    
    def test_full_event_status(self, client):
        """Test status for full event"""
        # Make event full
        events[0]['registeredUsers'] = events[0]['totalSeats']
        
        response = client.get('/api/events/1')
        data = json.loads(response.data)
        assert data['status'] == 'full'
    
    def test_past_event_status(self, client):
        """Test status for completed event"""
        # Set event in the past
        events[0]['date'] = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        
        response = client.get('/api/events/1')
        data = json.loads(response.data)
        assert data['status'] == 'completed'
    
    def test_today_event_status(self, client):
        """Test status for event happening today"""
        # Set event to today
        events[0]['date'] = datetime.now().strftime('%Y-%m-%d')
        
        response = client.get('/api/events/1')
        data = json.loads(response.data)
        assert data['status'] == 'today'


class TestDataValidation:
    """Test data validation and edge cases"""
    
    def test_remaining_seats_calculation(self, client):
        """Test correct calculation of remaining seats"""
        response = client.get('/api/events/1')
        data = json.loads(response.data)
        
        expected_remaining = data['totalSeats'] - data['registeredUsers']
        assert data['remainingSeats'] == expected_remaining
    
    def test_event_id_increment(self, client):
        """Test that event IDs increment correctly"""
        new_event = {
            'title': 'Test Event',
            'description': 'Test',
            'date': datetime.now().strftime('%Y-%m-%d'),
            'time': '10:00 AM',
            'location': 'Test',
            'category': 'Technology',
            'type': 'Conference',
            'totalSeats': 100
        }
        
        response = client.post('/api/events',
                              data=json.dumps(new_event),
                              content_type='application/json')
        data = json.loads(response.data)
        assert data['id'] == 3
    
    def test_registration_timestamp(self, client):
        """Test that registrations have timestamps"""
        registration_data = {
            'eventId': 1,
            'name': 'Test User',
            'email': 'test@example.com'
        }
        
        response = client.post('/api/register',
                              data=json.dumps(registration_data),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'timestamp' in data['registration']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
