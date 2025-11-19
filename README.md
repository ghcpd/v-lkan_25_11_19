# Event Management App

A minimal, visually appealing event management web app built with Flask + SocketIO. Features include browsing, registering, real-time updates, offline support via Service Worker and localStorage recent events.

Usage:
- python -m venv .venv
- .venv\\Scripts\\activate
- pip install -r requirements.txt
- python run.py

Run tests
- pytest

Docker
- docker build -t eventapp .
- docker run -p 5000:5000 eventapp

