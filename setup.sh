#!/usr/bin/env bash
set -e
# Simple setup script
python -m pip install --upgrade pip
pip install -r requirements.txt
# Create sqlite DB if not exists and run migrations via app startup
python -c "from app.db import engine; from app import models; models.Base.metadata.create_all(bind=engine); print('DB ready')"
echo 'Setup complete.'
