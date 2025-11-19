// Event Management System - Frontend JavaScript
// Handles all client-side interactions, real-time updates, and offline features

const API_BASE = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    ? 'http://localhost:5000/api'
    : '/api';

const SOCKET_URL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    ? 'http://localhost:5000'
    : window.location.origin;

let socket;
let allEvents = [];
let userEmail = localStorage.getItem('userEmail') || '';

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
    setupWebSocket();
    loadRecentlyViewed();
    
    // Register Service Worker
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/service-worker.js')
            .then(reg => console.log('Service Worker registered'))
            .catch(err => console.log('Service Worker registration failed:', err));
    }
});

// Initialize application
async function initializeApp() {
    await loadEvents();
    await loadStats();
    await loadFilters();
}

// Setup event listeners
function setupEventListeners() {
    // Search
    document.getElementById('searchInput').addEventListener('input', debounce(filterEvents, 300));
    
    // Filters
    document.getElementById('categoryFilter').addEventListener('change', filterEvents);
    document.getElementById('typeFilter').addEventListener('change', filterEvents);
    
    // Create Event
    document.getElementById('createEventBtn').addEventListener('click', openCreateEventModal);
    document.getElementById('createEventForm').addEventListener('submit', handleCreateEvent);
    
    // Registration
    document.getElementById('registerForm').addEventListener('submit', handleRegister);
    
    // My Registrations
    document.getElementById('myRegistrationsLink').addEventListener('click', showMyRegistrations);
}

// Setup WebSocket connection
function setupWebSocket() {
    socket = io(SOCKET_URL);
    
    socket.on('connect', () => {
        console.log('WebSocket connected');
        updateConnectionStatus(true);
    });
    
    socket.on('disconnect', () => {
        console.log('WebSocket disconnected');
        updateConnectionStatus(false);
    });
    
    socket.on('registration_update', (data) => {
        handleRegistrationUpdate(data);
        showNotification(`${data.userName} just registered for an event!`);
    });
    
    socket.on('event_created', (event) => {
        allEvents.unshift(event);
        renderEvents(allEvents);
        showNotification('A new event has been created!');
    });
}

// Update connection status indicator
function updateConnectionStatus(connected) {
    const statusDot = document.querySelector('.status-dot');
    const statusText = document.querySelector('.status-text');
    
    if (connected) {
        statusDot.style.background = 'var(--success)';
        statusText.textContent = 'Live';
    } else {
        statusDot.style.background = 'var(--error)';
        statusText.textContent = 'Offline';
    }
}

// Load all events
async function loadEvents() {
    try {
        const response = await fetch(`${API_BASE}/events`);
        allEvents = await response.json();
        renderEvents(allEvents);
    } catch (error) {
        console.error('Error loading events:', error);
        showNotification('Failed to load events. Showing cached data.', 'error');
        loadCachedEvents();
    }
}

// Load cached events from localStorage
function loadCachedEvents() {
    const cached = localStorage.getItem('cachedEvents');
    if (cached) {
        allEvents = JSON.parse(cached);
        renderEvents(allEvents);
    }
}

// Load statistics
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/stats`);
        const stats = await response.json();
        
        animateNumber('totalEvents', stats.totalEvents);
        animateNumber('totalRegistrations', stats.totalRegistrations);
        animateNumber('totalSeats', stats.totalSeats);
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load filter options
async function loadFilters() {
    try {
        const [categoriesRes, typesRes] = await Promise.all([
            fetch(`${API_BASE}/categories`),
            fetch(`${API_BASE}/types`)
        ]);
        
        const categories = await categoriesRes.json();
        const types = await typesRes.json();
        
        const categoryFilter = document.getElementById('categoryFilter');
        const typeFilter = document.getElementById('typeFilter');
        
        categories.forEach(cat => {
            const option = document.createElement('option');
            option.value = cat;
            option.textContent = cat;
            categoryFilter.appendChild(option);
        });
        
        types.forEach(type => {
            const option = document.createElement('option');
            option.value = type;
            option.textContent = type;
            typeFilter.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading filters:', error);
    }
}

// Filter events based on search and filters
function filterEvents() {
    const search = document.getElementById('searchInput').value.toLowerCase();
    const category = document.getElementById('categoryFilter').value;
    const type = document.getElementById('typeFilter').value;
    
    let filtered = allEvents;
    
    if (search) {
        filtered = filtered.filter(e => 
            e.title.toLowerCase().includes(search) || 
            e.description.toLowerCase().includes(search)
        );
    }
    
    if (category) {
        filtered = filtered.filter(e => e.category === category);
    }
    
    if (type) {
        filtered = filtered.filter(e => e.type === type);
    }
    
    renderEvents(filtered);
}

// Render events to the grid
function renderEvents(events) {
    const grid = document.getElementById('eventsGrid');
    
    if (events.length === 0) {
        grid.innerHTML = `
            <div class="loading-spinner">
                <p style="color: var(--text-secondary);">No events found. Try adjusting your filters.</p>
            </div>
        `;
        return;
    }
    
    grid.innerHTML = events.map(event => createEventCard(event)).join('');
    
    // Cache events
    localStorage.setItem('cachedEvents', JSON.stringify(allEvents));
}

// Create event card HTML
function createEventCard(event) {
    const remainingSeats = event.totalSeats - event.registeredUsers;
    const statusBadge = getStatusBadge(event.status);
    const seatsClass = remainingSeats === 0 ? 'seats-none' : remainingSeats < 20 ? 'seats-low' : 'seats-remaining';
    
    return `
        <div class="event-card" onclick="showEventDetail(${event.id})">
            <img src="${event.imageUrl}" alt="${event.title}" class="event-image" 
                 onerror="this.src='data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%22800%22 height=%22200%22><rect fill=%22%23667eea%22 width=%22800%22 height=%22200%22/></svg>'">
            <div class="event-content">
                <div class="event-header">
                    <div class="event-badges">
                        <span class="badge badge-category">${event.category}</span>
                        <span class="badge badge-type">${event.type}</span>
                        ${statusBadge}
                    </div>
                    <h3 class="event-title">${event.title}</h3>
                    <p class="event-description">${event.description}</p>
                </div>
                
                <div class="event-meta">
                    <div class="meta-item">
                        <svg class="meta-icon" width="16" height="16" viewBox="0 0 16 16" fill="none">
                            <path d="M13 2H3C2.44772 2 2 2.44772 2 3V13C2 13.5523 2.44772 14 3 14H13C13.5523 14 14 13.5523 14 13V3C14 2.44772 13.5523 2 13 2Z" stroke="currentColor" stroke-width="1.5"/>
                            <path d="M11 1V3M5 1V3M2 6H14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                        </svg>
                        <span>${event.date} at ${event.time}</span>
                    </div>
                    <div class="meta-item">
                        <svg class="meta-icon" width="16" height="16" viewBox="0 0 16 16" fill="none">
                            <path d="M8 14C11.3137 14 14 11.3137 14 8C14 4.68629 11.3137 2 8 2C4.68629 2 2 4.68629 2 8C2 11.3137 4.68629 14 8 14Z" stroke="currentColor" stroke-width="1.5"/>
                            <path d="M5 8L8 8L8 4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                        </svg>
                        <span>${event.location}</span>
                    </div>
                </div>
                
                <div class="event-footer">
                    <div class="seats-info">
                        <span class="seats-label">Available</span>
                        <span class="seats-count ${seatsClass}">${remainingSeats}/${event.totalSeats}</span>
                    </div>
                    <div class="seats-info">
                        <span class="seats-label">Registered</span>
                        <span class="seats-count">${event.registeredUsers}</span>
                    </div>
                </div>
            </div>
        </div>
    `;
}

// Get status badge HTML
function getStatusBadge(status) {
    const badges = {
        'completed': '<span class="badge badge-status">Completed</span>',
        'full': '<span class="badge badge-full">Full</span>',
        'today': '<span class="badge badge-today">Today</span>',
        'upcoming': ''
    };
    return badges[status] || '';
}

// Show event detail modal
async function showEventDetail(eventId) {
    try {
        const response = await fetch(`${API_BASE}/events/${eventId}`);
        const event = await response.json();
        
        // Save to recently viewed
        saveToRecentlyViewed(event);
        
        const isRegistered = await checkIfRegistered(eventId);
        const remainingSeats = event.totalSeats - event.registeredUsers;
        const canRegister = remainingSeats > 0 && event.status !== 'completed' && !isRegistered;
        
        document.getElementById('modalBody').innerHTML = `
            <div class="event-detail">
                <div class="event-detail-header">
                    <img src="${event.imageUrl}" alt="${event.title}" class="event-detail-image"
                         onerror="this.style.display='none'">
                    <div class="event-badges">
                        <span class="badge badge-category">${event.category}</span>
                        <span class="badge badge-type">${event.type}</span>
                        ${getStatusBadge(event.status)}
                    </div>
                    <h2 class="event-detail-title">${event.title}</h2>
                    <p class="event-detail-description">${event.description}</p>
                </div>
                
                <div class="event-detail-grid">
                    <div class="detail-item">
                        <div class="detail-label">Date & Time</div>
                        <div class="detail-value">${event.date} at ${event.time}</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Location</div>
                        <div class="detail-value">${event.location}</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Total Capacity</div>
                        <div class="detail-value">${event.totalSeats} seats</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Registered</div>
                        <div class="detail-value">${event.registeredUsers} people</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Available Seats</div>
                        <div class="detail-value ${remainingSeats === 0 ? 'seats-none' : 'seats-remaining'}">${remainingSeats} seats</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Status</div>
                        <div class="detail-value">${event.status.charAt(0).toUpperCase() + event.status.slice(1)}</div>
                    </div>
                </div>
                
                <div class="event-detail-actions">
                    ${canRegister ? 
                        `<button class="btn-primary btn-block" onclick="openRegisterModal(${event.id})">
                            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                                <path d="M16.5 6.5L8 15L3.5 10.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                            </svg>
                            Register Now
                        </button>` :
                        isRegistered ?
                        `<button class="btn-success btn-block">
                            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                                <path d="M16.5 6.5L8 15L3.5 10.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                            </svg>
                            Already Registered
                        </button>` :
                        `<button class="btn-disabled btn-block">Registration Closed</button>`
                    }
                </div>
            </div>
        `;
        
        document.getElementById('eventModal').classList.add('active');
    } catch (error) {
        console.error('Error loading event details:', error);
        showNotification('Failed to load event details', 'error');
    }
}

// Check if user is registered for event
async function checkIfRegistered(eventId) {
    if (!userEmail) return false;
    
    try {
        const response = await fetch(`${API_BASE}/registrations/${encodeURIComponent(userEmail)}`);
        const registrations = await response.json();
        return registrations.some(r => r.eventId === eventId);
    } catch (error) {
        return false;
    }
}

// Open registration modal
function openRegisterModal(eventId) {
    document.getElementById('registerEventId').value = eventId;
    
    // Pre-fill email if saved
    if (userEmail) {
        document.getElementById('registerEmail').value = userEmail;
    }
    
    closeModal();
    document.getElementById('registerModal').classList.add('active');
}

// Handle registration
async function handleRegister(e) {
    e.preventDefault();
    
    const eventId = parseInt(document.getElementById('registerEventId').value);
    const name = document.getElementById('registerName').value;
    const email = document.getElementById('registerEmail').value;
    
    try {
        const response = await fetch(`${API_BASE}/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ eventId, name, email })
        });
        
        if (response.ok) {
            const data = await response.json();
            
            // Save email for future
            userEmail = email;
            localStorage.setItem('userEmail', email);
            
            showNotification('Successfully registered for the event!');
            closeRegisterModal();
            
            // Update local event data
            const event = allEvents.find(e => e.id === eventId);
            if (event) {
                event.registeredUsers++;
            }
            
            renderEvents(allEvents);
        } else {
            const error = await response.json();
            showNotification(error.error || 'Registration failed', 'error');
        }
    } catch (error) {
        console.error('Registration error:', error);
        showNotification('Registration failed. Please try again.', 'error');
    }
}

// Handle registration update from WebSocket
function handleRegistrationUpdate(data) {
    const event = allEvents.find(e => e.id === data.eventId);
    if (event) {
        event.registeredUsers = data.registeredUsers;
        renderEvents(allEvents);
        
        // Update modal if open
        const modal = document.getElementById('eventModal');
        if (modal.classList.contains('active')) {
            const eventIdInModal = parseInt(modal.querySelector('[data-event-id]')?.getAttribute('data-event-id') || 0);
            if (eventIdInModal === data.eventId) {
                showEventDetail(data.eventId);
            }
        }
    }
}

// Open create event modal
function openCreateEventModal() {
    document.getElementById('createEventModal').classList.add('active');
}

// Close create event modal
function closeCreateEventModal() {
    document.getElementById('createEventModal').classList.remove('active');
    document.getElementById('createEventForm').reset();
}

// Handle create event
async function handleCreateEvent(e) {
    e.preventDefault();
    
    const eventData = {
        title: document.getElementById('eventTitle').value,
        description: document.getElementById('eventDescription').value,
        date: document.getElementById('eventDate').value,
        time: formatTime(document.getElementById('eventTime').value),
        location: document.getElementById('eventLocation').value,
        category: document.getElementById('eventCategory').value,
        type: document.getElementById('eventType').value,
        totalSeats: parseInt(document.getElementById('eventSeats').value)
    };
    
    try {
        const response = await fetch(`${API_BASE}/events`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(eventData)
        });
        
        if (response.ok) {
            showNotification('Event created successfully!');
            closeCreateEventModal();
            await loadEvents();
        } else {
            showNotification('Failed to create event', 'error');
        }
    } catch (error) {
        console.error('Create event error:', error);
        showNotification('Failed to create event', 'error');
    }
}

// Format time to AM/PM
function formatTime(time24) {
    const [hours, minutes] = time24.split(':');
    const hour = parseInt(hours);
    const ampm = hour >= 12 ? 'PM' : 'AM';
    const hour12 = hour % 12 || 12;
    return `${hour12}:${minutes} ${ampm}`;
}

// Show my registrations
async function showMyRegistrations(e) {
    e.preventDefault();
    
    if (!userEmail) {
        userEmail = prompt('Please enter your email to view registrations:');
        if (!userEmail) return;
        localStorage.setItem('userEmail', userEmail);
    }
    
    try {
        const response = await fetch(`${API_BASE}/registrations/${encodeURIComponent(userEmail)}`);
        const registrations = await response.json();
        
        if (registrations.length === 0) {
            showNotification('You have no registrations yet.');
            return;
        }
        
        const events = registrations.map(r => r.event);
        renderEvents(events);
        showNotification(`Showing ${registrations.length} registered event(s)`);
    } catch (error) {
        console.error('Error loading registrations:', error);
        showNotification('Failed to load registrations', 'error');
    }
}

// Save to recently viewed
function saveToRecentlyViewed(event) {
    let recent = JSON.parse(localStorage.getItem('recentlyViewed') || '[]');
    
    // Remove if already exists
    recent = recent.filter(e => e.id !== event.id);
    
    // Add to beginning
    recent.unshift(event);
    
    // Keep only last 6
    recent = recent.slice(0, 6);
    
    localStorage.setItem('recentlyViewed', JSON.stringify(recent));
    loadRecentlyViewed();
}

// Load recently viewed events
function loadRecentlyViewed() {
    const recent = JSON.parse(localStorage.getItem('recentlyViewed') || '[]');
    
    if (recent.length === 0) {
        document.getElementById('recentSection').style.display = 'none';
        return;
    }
    
    document.getElementById('recentSection').style.display = 'block';
    document.getElementById('recentGrid').innerHTML = recent.map(event => createEventCard(event)).join('');
}

// Close modal
function closeModal() {
    document.getElementById('eventModal').classList.remove('active');
}

// Close register modal
function closeRegisterModal() {
    document.getElementById('registerModal').classList.remove('active');
    document.getElementById('registerForm').reset();
}

// Show notification
function showNotification(message, type = 'success') {
    const notification = document.getElementById('notification');
    const text = document.getElementById('notificationText');
    
    text.textContent = message;
    notification.classList.add('show');
    
    setTimeout(() => {
        notification.classList.remove('show');
    }, 4000);
}

// Animate number counter
function animateNumber(elementId, target) {
    const element = document.getElementById(elementId);
    const duration = 2000;
    const start = 0;
    const increment = target / (duration / 16);
    let current = start;
    
    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            element.textContent = target;
            clearInterval(timer);
        } else {
            element.textContent = Math.floor(current);
        }
    }, 16);
}

// Debounce helper
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Close modals on escape key
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        closeModal();
        closeRegisterModal();
        closeCreateEventModal();
    }
});
