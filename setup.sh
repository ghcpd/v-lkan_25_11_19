@echo off
REM Sets up the Python virtualenv and installs dependencies
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
powershell -Command "Write-Host 'Ready'"
