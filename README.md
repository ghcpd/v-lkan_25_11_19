# Event Management Web Application

A modern, visually stunning event management system that allows users to create, browse, and register for events with real-time updates, offline browsing capabilities, and comprehensive tracking features.

![Event Management System](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![Flask](https://img.shields.io/badge/flask-3.0.0-red.svg)
![License](https://img.shields.io/badge/license-MIT-purple.svg)

## 🌟 Features

### User-Facing Features

#### Event Browsing
- **Modern Card Layout**: Events displayed in visually appealing cards with images, titles, dates, locations, and available seats
- **Advanced Search**: Real-time search functionality across event titles and descriptions
- **Smart Filtering**: Filter events by category (Technology, Business, Design, etc.) and type (Conference, Workshop, Seminar, etc.)
- **Detailed Event View**: Click any event to see full details including complete description, capacity, and registration status

#### Event Registration
- **Simple Registration Form**: Easy-to-use form with name and email fields
- **Real-Time Updates**: Live update of registration counts and remaining seats via WebSocket
- **Visual Feedback**: Registration button transforms to "Registered" state with color change and icon
- **Duplicate Prevention**: System prevents multiple registrations from the same email

#### Dynamic Interactions
- **Automatic Status Updates**: Event cards show status badges (Upcoming, Today, Full, Completed)
- **WebSocket Notifications**: Real-time toast notifications when new users register
- **Local Storage**: Recently viewed events are saved for quick access
- **Offline Support**: Service Worker caches events for offline browsing

#### Event Creation
- **Intuitive Form**: Create new events with all necessary details
- **Real-Time Broadcasting**: New events instantly appear for all connected users
- **Image Support**: Add custom images or use beautiful placeholder gradients

## 🎨 UI/UX Design

### Visual Design Highlights
- **Dark Theme**: Modern dark color scheme with gradient accents
- **Gradient Elements**: Beautiful purple-blue gradients throughout the interface
- **Smooth Animations**: Subtle hover effects, transitions, and loading states
- **Responsive Layout**: Fully responsive design works perfectly on desktop, tablet, and mobile
- **Custom Typography**: Clean, modern Inter font family
- **Visual Hierarchy**: Clear information structure with proper spacing and sizing

### Color Scheme
```css
Primary Gradient: #667eea → #764ba2
Background: #0f1117 (Dark)
Cards: #1e2130
Success: #48bb78
Warning: #f6ad55
Error: #fc8181
```

## 📁 Project Structure

```
event-management-system/
├── backend/
│   └── app.py                  # Flask backend with REST API and WebSocket
├── frontend/
│   ├── index.html             # Main HTML structure
│   ├── styles.css             # Comprehensive styling
│   ├── app.js                 # Frontend JavaScript logic
│   ├── service-worker.js      # Offline caching functionality
│   └── manifest.json          # PWA manifest
├── tests/
│   ├── __init__.py
│   ├── test_api.py            # Unit tests for API endpoints
│   └── test_integration.py    # Integration and E2E tests
├── reports/                    # Generated test reports
├── Dockerfile                  # Docker configuration
├── requirements.txt            # Python dependencies
├── setup.sh                    # Linux/Mac setup script
├── setup.bat                   # Windows setup script
├── run_test.sh                # Linux/Mac test runner
├── run_test.bat               # Windows test runner
├── test_report_template.json  # Test report template
└── README.md                  # This file
```

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Safari, Edge)
- Docker (optional, for containerized deployment)

### Option 1: Local Installation (Linux/Mac)

```bash
# 1. Clone the repository
git clone <repository-url>
cd event-management-system

# 2. Run setup script
chmod +x setup.sh
./setup.sh

# The script will:
# - Create a virtual environment
# - Install all dependencies
# - Run tests to verify installation
```

### Option 2: Local Installation (Windows)

```cmd
# 1. Clone the repository
git clone <repository-url>
cd event-management-system

# 2. Run setup script
setup.bat

# The script will:
# - Create a virtual environment
# - Install all dependencies
# - Run tests to verify installation
```

### Option 3: Docker Installation

```bash
# Build Docker image
docker build -t event-management .

# Run container
docker run -p 5000:5000 event-management

# Access the application at http://localhost:5000
```

### Manual Installation

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate.bat

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run tests
pytest tests/ -v
```

## 🎯 Usage

### Starting the Application

#### Using Python directly:
```bash
# Activate virtual environment first
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate.bat  # Windows

# Run the application
python backend/app.py
```

#### Using Docker:
```bash
docker run -p 5000:5000 event-management
```

The application will be available at: **http://localhost:5000**

### User Guide

#### Browsing Events
1. Visit the homepage to see all available events
2. Use the search bar to find specific events by title or description
3. Apply filters to narrow down events by category or type
4. Click on any event card to view full details

#### Registering for Events
1. Click on an event to view details
2. Click the "Register Now" button
3. Fill in your name and email
4. Submit the form
5. You'll receive a confirmation notification
6. The button will change to "Already Registered"

#### Creating Events
1. Click "Create Event" in the navigation bar
2. Fill in all event details:
   - Title and description
   - Date and time
   - Location
   - Category and type
   - Total seats available
3. Submit the form
4. The event will appear immediately for all users

#### Viewing Your Registrations
1. Click "My Events" in the navigation
2. Enter your email when prompted (saved for future visits)
3. View all events you've registered for

## 🔌 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### Get All Events
```http
GET /api/events
```

**Query Parameters:**
- `category` (optional): Filter by category
- `type` (optional): Filter by event type
- `search` (optional): Search in title/description

**Response:**
```json
[
  {
    "id": 1,
    "title": "Tech Conference 2025",
    "description": "...",
    "date": "2025-12-01",
    "time": "09:00 AM",
    "location": "San Francisco",
    "category": "Technology",
    "type": "Conference",
    "totalSeats": 500,
    "registeredUsers": 342,
    "remainingSeats": 158,
    "status": "upcoming",
    "imageUrl": "..."
  }
]
```

#### Get Single Event
```http
GET /api/events/{id}
```

**Response:** Single event object (same structure as above)

#### Create Event
```http
POST /api/events
```

**Request Body:**
```json
{
  "title": "Event Title",
  "description": "Event description",
  "date": "2025-12-01",
  "time": "09:00 AM",
  "location": "Location",
  "category": "Technology",
  "type": "Conference",
  "totalSeats": 100
}
```

**Response:** Created event object (201 Created)

#### Register for Event
```http
POST /api/register
```

**Request Body:**
```json
{
  "eventId": 1,
  "name": "John Doe",
  "email": "john@example.com"
}
```

**Response:**
```json
{
  "success": true,
  "registration": {
    "id": 1,
    "eventId": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "timestamp": "2025-11-19T10:30:00Z"
  },
  "event": { /* updated event object */ }
}
```

#### Get User Registrations
```http
GET /api/registrations/{email}
```

**Response:** Array of registration objects with event details

#### Get Categories
```http
GET /api/categories
```

**Response:** Array of category strings

#### Get Event Types
```http
GET /api/types
```

**Response:** Array of event type strings

#### Get Statistics
```http
GET /api/stats
```

**Response:**
```json
{
  "totalEvents": 6,
  "totalRegistrations": 120,
  "totalSeats": 2000,
  "occupiedSeats": 1450
}
```

### WebSocket Events

**Connection:**
```javascript
socket = io('http://localhost:5000');
```

**Events Received:**
- `connect`: Connection established
- `registration_update`: New registration occurred
  ```json
  {
    "eventId": 1,
    "registeredUsers": 343,
    "remainingSeats": 157,
    "userName": "John Doe"
  }
  ```
- `event_created`: New event was created

## 🧪 Testing

### Running Tests

#### Linux/Mac:
```bash
# Run all tests
./run_test.sh

# Run specific test file
pytest tests/test_api.py -v

# Run with coverage
pytest tests/ --cov=backend --cov-report=html
```

#### Windows:
```cmd
# Run all tests
run_test.bat

# Run specific test file
pytest tests\test_api.py -v

# Run with coverage
pytest tests/ --cov=backend --cov-report=html
```

### Test Coverage

The test suite includes:

**Unit Tests (`test_api.py`):**
- ✅ Event retrieval and filtering
- ✅ Event creation
- ✅ Registration functionality
- ✅ Duplicate registration prevention
- ✅ Full event handling
- ✅ User registration retrieval
- ✅ Statistics calculation
- ✅ Event status determination

**Integration Tests (`test_integration.py`):**
- ✅ Complete registration workflow
- ✅ Event creation and registration flow
- ✅ Multiple registrations per user
- ✅ Search and filter workflows
- ✅ Concurrent registration handling
- ✅ Statistics updates
- ✅ Data consistency checks

### Test Reports

After running `./run_test.sh` or `run_test.bat`, reports are generated in the `reports/` directory:
- `htmlcov/index.html` - Coverage report (open in browser)
- `test_report_*.json` - JSON test results

## 🐛 Troubleshooting

### Common Issues

#### Port Already in Use
```
Error: Port 5000 is already in use
```
**Solution:** Kill the process using port 5000 or change the port in `backend/app.py`:
```python
socketio.run(app, host='0.0.0.0', port=5001, debug=True)
```

#### Module Not Found
```
ModuleNotFoundError: No module named 'flask'
```
**Solution:** Ensure virtual environment is activated and dependencies are installed:
```bash
source venv/bin/activate  # or venv\Scripts\activate.bat on Windows
pip install -r requirements.txt
```

#### WebSocket Connection Failed
```
WebSocket connection failed
```
**Solution:** 
1. Ensure the backend is running
2. Check if firewall is blocking the connection
3. Verify the WebSocket URL in `frontend/app.js` matches your backend URL

#### Tests Failing
```
Tests failed with import errors
```
**Solution:**
```bash
# Ensure you're in the project root directory
export PYTHONPATH="${PYTHONPATH}:$(pwd)"  # Linux/Mac
# or
set PYTHONPATH=%PYTHONPATH%;%CD%  # Windows

# Then run tests
pytest tests/ -v
```

#### Docker Build Fails
```
Docker build failed
```
**Solution:**
1. Ensure Docker is running
2. Check Dockerfile syntax
3. Verify all required files exist
4. Try building with `--no-cache`:
   ```bash
   docker build --no-cache -t event-management .
   ```

### Performance Issues

#### Slow Initial Load
- Service Worker is caching resources on first visit
- Subsequent visits will be much faster

#### WebSocket Disconnections
- Check network stability
- Backend may have restarted
- Page will attempt to reconnect automatically

## 🔒 Security Considerations

- **Input Validation**: All user inputs are validated on the backend
- **Email Validation**: Email format is checked before registration
- **Duplicate Prevention**: System prevents duplicate registrations
- **CORS**: Configured to allow connections from trusted origins
- **No Sensitive Data**: No passwords or payment information stored

## 🚀 Deployment

### Production Deployment Checklist

1. **Environment Variables:**
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=<secure-random-key>
   ```

2. **Database:** Replace in-memory storage with PostgreSQL/MongoDB

3. **Web Server:** Use Gunicorn or uWSGI instead of Flask dev server:
   ```bash
   gunicorn -k eventlet -w 1 backend.app:app --bind 0.0.0.0:5000
   ```

4. **Reverse Proxy:** Configure Nginx or Apache

5. **HTTPS:** Enable SSL certificates (Let's Encrypt)

6. **Monitoring:** Set up logging and error tracking

## 📝 License

This project is licensed under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📧 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check the troubleshooting section above
- Review the test files for usage examples

## 🎉 Acknowledgments

- Flask and Flask-SocketIO for the backend framework
- Socket.IO for real-time communication
- Inter font family for beautiful typography
- Unsplash for placeholder images

---

**Built with ❤️ using Flask, WebSocket, and Modern JavaScript**