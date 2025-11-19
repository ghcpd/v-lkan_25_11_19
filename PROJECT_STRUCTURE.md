# Event Management System - Project Structure

```
event-management-system/
│
├── 📁 backend/                      # Backend application
│   ├── __init__.py                  # Python package initializer
│   └── app.py                       # Flask backend with REST API & WebSocket
│                                      - Event management endpoints
│                                      - Registration system
│                                      - Real-time WebSocket communication
│                                      - CORS configuration
│
├── 📁 frontend/                     # Frontend application
│   ├── index.html                   # Main HTML structure
│   │                                  - Responsive navigation
│   │                                  - Hero section with statistics
│   │                                  - Event cards grid
│   │                                  - Modals (detail, register, create)
│   │                                  - Toast notifications
│   │
│   ├── styles.css                   # Modern CSS styling
│   │                                  - Dark theme design
│   │                                  - Gradient elements
│   │                                  - Responsive grid layout
│   │                                  - Smooth animations
│   │                                  - Custom scrollbar
│   │
│   ├── app.js                       # Frontend JavaScript logic
│   │                                  - API integration
│   │                                  - WebSocket handling
│   │                                  - Event rendering
│   │                                  - Form submissions
│   │                                  - LocalStorage management
│   │                                  - Real-time updates
│   │
│   ├── service-worker.js            # PWA service worker
│   │                                  - Offline caching
│   │                                  - Resource management
│   │
│   └── manifest.json                # PWA manifest
│                                      - App metadata
│                                      - Icon configuration
│
├── 📁 tests/                        # Test suite
│   ├── __init__.py                  # Test package initializer
│   │
│   ├── test_api.py                  # Unit tests (45+ tests)
│   │                                  - Event endpoints
│   │                                  - Registration logic
│   │                                  - Filtering & search
│   │                                  - Data validation
│   │                                  - Edge cases
│   │
│   └── test_integration.py          # Integration tests (20+ tests)
│                                      - Complete workflows
│                                      - User journeys
│                                      - Concurrent operations
│                                      - Data consistency
│
├── 📁 reports/                      # Generated test reports (created by tests)
│   ├── htmlcov/                     # HTML coverage report
│   ├── unit_tests.json              # Unit test results
│   ├── integration_tests.json       # Integration test results
│   └── test_report_*.json           # Timestamped reports
│
├── 📄 requirements.txt              # Python dependencies
│   │                                  - Flask 3.0.0
│   │                                  - flask-cors 4.0.0
│   │                                  - flask-socketio 5.3.5
│   │                                  - python-socketio 5.10.0
│   │                                  - eventlet 0.33.3
│   │                                  - pytest 7.4.3
│   │                                  - pytest-cov 4.1.0
│
├── 🐳 Dockerfile                    # Docker configuration
│   │                                  - Python 3.11 base
│   │                                  - Multi-stage build
│   │                                  - Health check
│   │                                  - Port 5000 exposed
│
├── 🔧 setup.sh                      # Linux/Mac setup script
│   │                                  - Virtual environment creation
│   │                                  - Dependency installation
│   │                                  - Directory preparation
│   │                                  - Test execution
│
├── 🔧 setup.bat                     # Windows setup script
│   │                                  - Same as setup.sh for Windows
│
├── 🧪 run_test.sh                   # Linux/Mac test runner
│   │                                  - Unit tests
│   │                                  - Integration tests
│   │                                  - Coverage report
│   │                                  - JSON report generation
│
├── 🧪 run_test.bat                  # Windows test runner
│   │                                  - Same as run_test.sh for Windows
│
├── 📊 test_report_template.json    # Test report template
│   │                                  - Report structure
│   │                                  - Metadata fields
│
├── 📖 README.md                     # Comprehensive documentation
│   │                                  - Features overview
│   │                                  - Installation guide
│   │                                  - API documentation
│   │                                  - Testing instructions
│   │                                  - Troubleshooting
│
├── 🚀 QUICKSTART.md                 # Quick start guide
│   │                                  - 3-step setup
│   │                                  - Key features
│   │                                  - API quick reference
│
└── .gitignore                       # Git ignore rules
                                       - Python artifacts
                                       - Virtual environments
                                       - Test reports
                                       - IDE files

```

## File Counts

- **Total Files**: 20
- **Python Files**: 4 (app.py, 2 test files, 2 __init__.py)
- **Frontend Files**: 5 (HTML, CSS, JS, SW, Manifest)
- **Configuration Files**: 7 (Dockerfile, requirements.txt, scripts)
- **Documentation Files**: 4 (README, QUICKSTART, template, structure)

## Lines of Code

- **Backend (app.py)**: ~340 lines
- **Frontend (HTML)**: ~280 lines
- **Frontend (CSS)**: ~730 lines
- **Frontend (JS)**: ~620 lines
- **Tests**: ~520 lines
- **Total**: ~2,500+ lines

## Key Technologies

### Backend
- **Flask** - Web framework
- **Flask-SocketIO** - WebSocket support
- **Flask-CORS** - Cross-origin requests
- **Eventlet** - Concurrent networking

### Frontend
- **Vanilla JavaScript** - No framework dependencies
- **Socket.IO Client** - Real-time communication
- **Service Worker API** - Offline functionality
- **LocalStorage API** - Data persistence

### Testing
- **pytest** - Testing framework
- **pytest-cov** - Coverage reporting

### DevOps
- **Docker** - Containerization
- **Bash/Batch** - Automation scripts

## Features Implemented

✅ Event browsing with card layout  
✅ Real-time search and filtering  
✅ Event registration system  
✅ WebSocket real-time updates  
✅ Service Worker offline caching  
✅ LocalStorage history tracking  
✅ Event creation interface  
✅ Responsive design  
✅ Dark theme UI  
✅ Toast notifications  
✅ Comprehensive test suite  
✅ Docker support  
✅ Automated setup scripts  
✅ Full API documentation  

## Architecture

```
┌─────────────┐          ┌──────────────┐
│   Browser   │◄────────►│   Frontend   │
│             │  HTTP    │   (Static)   │
└─────────────┘          └──────────────┘
       │                        │
       │ WebSocket              │ Fetch API
       │                        │
       ▼                        ▼
┌─────────────────────────────────────┐
│          Flask Backend              │
│  ┌──────────┐      ┌─────────────┐ │
│  │   API    │      │  WebSocket  │ │
│  │ Endpoints│      │   Handler   │ │
│  └──────────┘      └─────────────┘ │
│         │                  │        │
│         └──────┬───────────┘        │
│                ▼                    │
│       ┌────────────────┐            │
│       │  In-Memory DB  │            │
│       │  (events,      │            │
│       │  registrations)│            │
│       └────────────────┘            │
└─────────────────────────────────────┘
```

## Data Flow

1. **User Action** → Frontend captures event
2. **API Call** → Frontend sends HTTP request
3. **Processing** → Backend validates & processes
4. **Storage** → Data stored in memory
5. **WebSocket** → Real-time broadcast to all clients
6. **UI Update** → Frontend updates DOM
7. **Cache** → Service Worker caches responses
