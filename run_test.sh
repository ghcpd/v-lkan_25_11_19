#!/bin/bash

# Event Management System - Test Runner
# Executes full E2E testing pipeline with pytest

set -e  # Exit on error

echo "========================================="
echo "Event Management System - Test Suite"
echo "========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo -e "${YELLOW}Activating virtual environment...${NC}"
    if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
        source venv/Scripts/activate
    else
        source venv/bin/activate
    fi
    echo -e "${GREEN}✓ Virtual environment activated${NC}"
    echo ""
fi

# Create reports directory
mkdir -p reports

# Get timestamp
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
REPORT_FILE="reports/test_report_${TIMESTAMP}.json"

echo -e "${BLUE}Running comprehensive test suite...${NC}"
echo ""

# Run tests with coverage and generate JSON report
echo -e "${YELLOW}1. Running unit tests...${NC}"
python -m pytest tests/test_api.py -v --tb=short --json-report --json-report-file=reports/unit_tests.json

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Unit tests passed${NC}"
else
    echo -e "${RED}✗ Unit tests failed${NC}"
    TESTS_FAILED=1
fi
echo ""

echo -e "${YELLOW}2. Running integration tests...${NC}"
python -m pytest tests/test_integration.py -v --tb=short --json-report --json-report-file=reports/integration_tests.json

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Integration tests passed${NC}"
else
    echo -e "${RED}✗ Integration tests failed${NC}"
    TESTS_FAILED=1
fi
echo ""

echo -e "${YELLOW}3. Running all tests with coverage...${NC}"
python -m pytest tests/ -v --cov=backend --cov-report=html --cov-report=term --cov-report=json

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed with coverage${NC}"
else
    echo -e "${RED}✗ Some tests failed${NC}"
    TESTS_FAILED=1
fi
echo ""

# Generate test report
echo -e "${YELLOW}4. Generating test report...${NC}"

cat > "$REPORT_FILE" << EOF
{
  "test_run": {
    "timestamp": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
    "environment": "local",
    "python_version": "$(python --version 2>&1 | awk '{print $2}')"
  },
  "summary": {
    "total_tests": "$(python -m pytest tests/ --collect-only -q | tail -n 1 | awk '{print $1}')",
    "status": "$([ -z "$TESTS_FAILED" ] && echo "PASSED" || echo "FAILED")"
  },
  "coverage_report": "reports/htmlcov/index.html",
  "unit_tests_report": "reports/unit_tests.json",
  "integration_tests_report": "reports/integration_tests.json"
}
EOF

echo -e "${GREEN}✓ Test report generated: $REPORT_FILE${NC}"
echo ""

# Display summary
echo "========================================="
if [ -z "$TESTS_FAILED" ]; then
    echo -e "${GREEN}All tests passed successfully!${NC}"
else
    echo -e "${RED}Some tests failed. Please review the output above.${NC}"
fi
echo "========================================="
echo ""

echo "Test Reports:"
echo "  - Main report:        $REPORT_FILE"
echo "  - Coverage report:    reports/htmlcov/index.html"
echo "  - Unit tests:         reports/unit_tests.json"
echo "  - Integration tests:  reports/integration_tests.json"
echo ""

# Exit with appropriate code
if [ -z "$TESTS_FAILED" ]; then
    exit 0
else
    exit 1
fi
