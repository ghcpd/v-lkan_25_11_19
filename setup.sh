#!/bin/bash

# Event Management System - Setup Script
# This script installs dependencies, runs tests, and prepares directories

set -e  # Exit on error

echo "========================================="
echo "Event Management System - Setup"
echo "========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${YELLOW}Checking Python version...${NC}"
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Check if Python 3.8+ is installed
required_version="3.8"
if ! python -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
    echo -e "${RED}Error: Python 3.8 or higher is required${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python version check passed${NC}"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi
echo ""

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install --upgrade pip
pip install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Create necessary directories
echo -e "${YELLOW}Creating necessary directories...${NC}"
mkdir -p backend frontend tests logs data
echo -e "${GREEN}✓ Directories created${NC}"
echo ""

# Verify directory structure
echo -e "${YELLOW}Verifying project structure...${NC}"
required_files=(
    "backend/app.py"
    "frontend/index.html"
    "frontend/styles.css"
    "frontend/app.js"
    "frontend/service-worker.js"
    "tests/test_api.py"
    "tests/test_integration.py"
    "requirements.txt"
    "Dockerfile"
)

missing_files=()
for file in "${required_files[@]}"; do
    if [ ! -f "$file" ]; then
        missing_files+=("$file")
    fi
done

if [ ${#missing_files[@]} -eq 0 ]; then
    echo -e "${GREEN}✓ All required files present${NC}"
else
    echo -e "${RED}Error: Missing required files:${NC}"
    printf '%s\n' "${missing_files[@]}"
    exit 1
fi
echo ""

# Run tests
echo -e "${YELLOW}Running tests...${NC}"
python -m pytest tests/ -v --tb=short

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed${NC}"
else
    echo -e "${RED}✗ Some tests failed${NC}"
    exit 1
fi
echo ""

# Display setup summary
echo "========================================="
echo -e "${GREEN}Setup completed successfully!${NC}"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Run the application:"
echo "   python backend/app.py"
echo ""
echo "2. Or use Docker:"
echo "   docker build -t event-management ."
echo "   docker run -p 5000:5000 event-management"
echo ""
echo "3. Access the application:"
echo "   http://localhost:5000"
echo ""
echo "4. Run tests:"
echo "   ./run_test.sh"
echo ""
