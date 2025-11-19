# Quick Start Guide

## Get Started in 3 Steps

### 1️⃣ Install (Choose One)

**Windows:**
```cmd
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

**Docker:**
```bash
docker build -t event-management .
docker run -p 5000:5000 event-management
```

### 2️⃣ Run

**Python:**
```bash
# Activate virtual environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate.bat  # Windows

# Start server
python backend/app.py
```

**Docker:**
```bash
docker run -p 5000:5000 event-management
```

### 3️⃣ Visit

Open your browser: **http://localhost:5000**

---

## Test the Application

**Run Tests:**
```bash
./run_test.sh    # Linux/Mac
run_test.bat     # Windows
```

**View Coverage:**
```bash
open reports/htmlcov/index.html  # Linux/Mac
start reports\htmlcov\index.html # Windows
```

---

## Key Features to Try

✅ **Browse Events** - Beautiful card layout with filters  
✅ **Search Events** - Real-time search functionality  
✅ **Register** - One-click registration with confirmation  
✅ **Create Event** - Add your own events  
✅ **Real-Time Updates** - Watch registrations update live  
✅ **Offline Mode** - View cached events without internet  

---

## API Quick Reference

```
GET    /api/events           - List all events
GET    /api/events/{id}      - Get single event
POST   /api/events           - Create event
POST   /api/register         - Register for event
GET    /api/registrations/{email} - User registrations
GET    /api/stats            - System statistics
```

---

## Need Help?

📖 Full documentation: See **README.md**  
🐛 Issues? Check **Troubleshooting** section in README  
✅ Examples: Look at **tests/** directory
