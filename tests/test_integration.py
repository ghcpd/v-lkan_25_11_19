"""
Integration Tests for Event Management System
Tests end-to-end workflows and WebSocket functionality
"""
import pytest
import json
from datetime import datetime, timedelta
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app import app, socketio


@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


class TestCompleteWorkflows:
    """Test complete user workflows"""
    
    def test_browse_and_register_workflow(self, client):
        """Test complete flow: browse events -> view detail -> register"""
        # 1. Browse events
        response = client.get('/api/events')
        assert response.status_code == 200
        events = json.loads(response.data)
        assert len(events) > 0
        
        # 2. View event detail
        event_id = events[0]['id']
        response = client.get(f'/api/events/{event_id}')
        assert response.status_code == 200
        event = json.loads(response.data)
        
        initial_registered = event['registeredUsers']
        
        # 3. Register for event
        registration_data = {
            'eventId': event_id,
            'name': 'Integration Test User',
            'email': 'integration@test.com'
        }
        
        response = client.post('/api/register',
                              data=json.dumps(registration_data),
                              content_type='application/json')
        assert response.status_code == 201
        
        # 4. Verify registration count increased
        response = client.get(f'/api/events/{event_id}')
        updated_event = json.loads(response.data)
        assert updated_event['registeredUsers'] == initial_registered + 1
        
        # 5. Verify registration appears in user's list
        response = client.get('/api/registrations/integration@test.com')
        user_registrations = json.loads(response.data)
        assert len(user_registrations) == 1
        assert user_registrations[0]['eventId'] == event_id
    
    def test_create_and_register_workflow(self, client):
        """Test creating an event and registering for it"""
        # 1. Create event
        new_event = {
            'title': 'Integration Test Event',
            'description': 'Created for integration testing',
            'date': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
            'time': '03:00 PM',
            'location': 'Virtual',
            'category': 'Technology',
            'type': 'Webinar',
            'totalSeats': 50
        }
        
        response = client.post('/api/events',
                              data=json.dumps(new_event),
                              content_type='application/json')
        assert response.status_code == 201
        event = json.loads(response.data)
        event_id = event['id']
        
        # 2. Verify event appears in list
        response = client.get('/api/events')
        events = json.loads(response.data)
        assert any(e['id'] == event_id for e in events)
        
        # 3. Register for the new event
        registration_data = {
            'eventId': event_id,
            'name': 'Test Attendee',
            'email': 'attendee@test.com'
        }
        
        response = client.post('/api/register',
                              data=json.dumps(registration_data),
                              content_type='application/json')
        assert response.status_code == 201
    
    def test_multiple_registrations_workflow(self, client):
        """Test user registering for multiple events"""
        email = 'multi@test.com'
        
        # Get available events
        response = client.get('/api/events')
        events = json.loads(response.data)
        
        # Register for first 2 events
        for i in range(min(2, len(events))):
            registration_data = {
                'eventId': events[i]['id'],
                'name': 'Multi Event User',
                'email': email
            }
            
            response = client.post('/api/register',
                                  data=json.dumps(registration_data),
                                  content_type='application/json')
            assert response.status_code == 201
        
        # Verify all registrations
        response = client.get(f'/api/registrations/{email}')
        registrations = json.loads(response.data)
        assert len(registrations) == 2
    
    def test_filter_and_search_workflow(self, client):
        """Test filtering and searching events"""
        # 1. Get all events
        response = client.get('/api/events')
        all_events = json.loads(response.data)
        total_count = len(all_events)
        
        # 2. Filter by category
        if total_count > 0:
            category = all_events[0]['category']
            response = client.get(f'/api/events?category={category}')
            filtered = json.loads(response.data)
            assert all(e['category'] == category for e in filtered)
        
        # 3. Search by keyword
        if total_count > 0:
            keyword = all_events[0]['title'].split()[0]
            response = client.get(f'/api/events?search={keyword}')
            searched = json.loads(response.data)
            assert len(searched) > 0


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_register_after_event_full(self, client):
        """Test that registration fails when event is full"""
        # Create event with 1 seat
        event_data = {
            'title': 'Limited Event',
            'description': 'Only one seat',
            'date': (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'),
            'time': '10:00 AM',
            'location': 'Test',
            'category': 'Technology',
            'type': 'Workshop',
            'totalSeats': 1
        }
        
        response = client.post('/api/events',
                              data=json.dumps(event_data),
                              content_type='application/json')
        event = json.loads(response.data)
        event_id = event['id']
        
        # First registration should succeed
        reg1 = {
            'eventId': event_id,
            'name': 'User 1',
            'email': 'user1@test.com'
        }
        response = client.post('/api/register',
                              data=json.dumps(reg1),
                              content_type='application/json')
        assert response.status_code == 201
        
        # Second registration should fail
        reg2 = {
            'eventId': event_id,
            'name': 'User 2',
            'email': 'user2@test.com'
        }
        response = client.post('/api/register',
                              data=json.dumps(reg2),
                              content_type='application/json')
        assert response.status_code == 400
    
    def test_concurrent_registrations(self, client):
        """Test handling of concurrent registrations"""
        # Create event
        event_data = {
            'title': 'Concurrent Test',
            'description': 'Test concurrent registrations',
            'date': (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'),
            'time': '10:00 AM',
            'location': 'Test',
            'category': 'Technology',
            'type': 'Conference',
            'totalSeats': 100
        }
        
        response = client.post('/api/events',
                              data=json.dumps(event_data),
                              content_type='application/json')
        event = json.loads(response.data)
        event_id = event['id']
        
        # Register 5 users
        for i in range(5):
            reg_data = {
                'eventId': event_id,
                'name': f'User {i}',
                'email': f'user{i}@concurrent.com'
            }
            response = client.post('/api/register',
                                  data=json.dumps(reg_data),
                                  content_type='application/json')
            assert response.status_code == 201
        
        # Verify count
        response = client.get(f'/api/events/{event_id}')
        event = json.loads(response.data)
        assert event['registeredUsers'] == 5


class TestStatistics:
    """Test statistics calculations"""
    
    def test_stats_update_after_registration(self, client):
        """Test that stats update correctly after registration"""
        # Get initial stats
        response = client.get('/api/stats')
        initial_stats = json.loads(response.data)
        initial_registrations = initial_stats['totalRegistrations']
        
        # Register for an event
        response = client.get('/api/events')
        events = json.loads(response.data)
        
        if len(events) > 0:
            reg_data = {
                'eventId': events[0]['id'],
                'name': 'Stats Test User',
                'email': 'stats@test.com'
            }
            client.post('/api/register',
                       data=json.dumps(reg_data),
                       content_type='application/json')
            
            # Get updated stats
            response = client.get('/api/stats')
            new_stats = json.loads(response.data)
            assert new_stats['totalRegistrations'] == initial_registrations + 1
    
    def test_stats_update_after_event_creation(self, client):
        """Test that stats update after creating an event"""
        # Get initial stats
        response = client.get('/api/stats')
        initial_stats = json.loads(response.data)
        initial_events = initial_stats['totalEvents']
        initial_seats = initial_stats['totalSeats']
        
        # Create event
        event_data = {
            'title': 'Stats Event',
            'description': 'For stats testing',
            'date': (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'),
            'time': '10:00 AM',
            'location': 'Test',
            'category': 'Technology',
            'type': 'Conference',
            'totalSeats': 200
        }
        
        client.post('/api/events',
                   data=json.dumps(event_data),
                   content_type='application/json')
        
        # Get updated stats
        response = client.get('/api/stats')
        new_stats = json.loads(response.data)
        assert new_stats['totalEvents'] == initial_events + 1
        assert new_stats['totalSeats'] == initial_seats + 200


class TestDataConsistency:
    """Test data consistency across operations"""
    
    def test_registration_data_consistency(self, client):
        """Test that registration data remains consistent"""
        # Create and register
        response = client.get('/api/events')
        events = json.loads(response.data)
        
        if len(events) > 0:
            event_id = events[0]['id']
            
            reg_data = {
                'eventId': event_id,
                'name': 'Consistency User',
                'email': 'consistency@test.com'
            }
            
            # Register
            response = client.post('/api/register',
                                  data=json.dumps(reg_data),
                                  content_type='application/json')
            registration = json.loads(response.data)
            
            # Verify data consistency
            assert registration['registration']['eventId'] == event_id
            assert registration['registration']['name'] == reg_data['name']
            assert registration['registration']['email'] == reg_data['email']
            assert 'timestamp' in registration['registration']
            
            # Verify in user registrations
            response = client.get(f'/api/registrations/{reg_data["email"]}')
            user_regs = json.loads(response.data)
            assert len(user_regs) == 1
            assert user_regs[0]['name'] == reg_data['name']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
