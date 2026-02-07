#!/bin/bash
# Quick test runner script for Backend API tests

set -e

echo "================================"
echo "Backend API Test Suite Runner"
echo "================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Parse command line arguments
TEST_TARGET="${1:-all}"
VERBOSE="${2:--v}"

echo -e "${YELLOW}Test Target:${NC} $TEST_TARGET"
echo -e "${YELLOW}Verbosity:${NC} $VERBOSE"
echo ""

# Function to run tests
run_tests() {
    local target=$1
    local description=$2

    echo -e "${GREEN}Running: ${description}${NC}"

    if [ "$target" = "all" ]; then
        pytest $VERBOSE
    else
        pytest $VERBOSE $target
    fi
}

# Main test execution
case $TEST_TARGET in
    all)
        run_tests "all" "All Backend Tests"
        ;;
    tasks)
        run_tests "test_tasks.py" "Task CRUD Tests"
        ;;
    auth)
        run_tests "test_auth.py" "Authentication Tests"
        ;;
    isolation)
        run_tests "test_isolation.py" "User Isolation Tests"
        ;;
    coverage)
        echo -e "${GREEN}Running tests with coverage report${NC}"
        pytest --cov=../../backend --cov-report=term-missing --cov-report=html
        echo ""
        echo -e "${GREEN}Coverage report generated in htmlcov/index.html${NC}"
        ;;
    quick)
        echo -e "${GREEN}Running quick test suite (no verbose output)${NC}"
        pytest -q
        ;;
    *)
        echo "Usage: ./run_tests.sh [TARGET] [VERBOSITY]"
        echo ""
        echo "Targets:"
        echo "  all        - Run all backend tests (default)"
        echo "  tasks      - Run task CRUD tests only"
        echo "  auth       - Run authentication tests only"
        echo "  isolation  - Run user isolation tests only"
        echo "  coverage   - Run with coverage report"
        echo "  quick      - Run with minimal output"
        echo ""
        echo "Verbosity:"
        echo "  -v         - Verbose (default)"
        echo "  -vv        - Extra verbose"
        echo "  -q         - Quiet"
        echo ""
        echo "Examples:"
        echo "  ./run_tests.sh                    # Run all tests"
        echo "  ./run_tests.sh tasks              # Run task tests"
        echo "  ./run_tests.sh all -vv            # Run all with extra verbosity"
        echo "  ./run_tests.sh coverage           # Run with coverage"
        exit 1
        ;;
esac

echo ""
echo -e "${GREEN}✓ Test run complete${NC}"
