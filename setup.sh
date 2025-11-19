#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

# Create virtual environment
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

# Initialize database
python - <<'PY'
from app.db import Base, engine
Base.metadata.create_all(bind=engine)
print("Database initialized")
PY

# Run tests
pytest -q

mkdir -p data

echo "Setup complete. Activate venv with 'source .venv/bin/activate'"
