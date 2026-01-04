#!/bin/bash

set -e

echo "=== User Processing Module - Test Execution (Linux/macOS) ==="
echo "Current OS: Linux/macOS"
echo ""

# Create logs directory if it doesn't exist
mkdir -p logs

# Get current timestamp
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')
LOG_FILE="logs/test_run.log"

# Initialize log file
echo "Starting test run at $TIMESTAMP" > "$LOG_FILE"
echo "Python version: $(python3 --version)" >> "$LOG_FILE"
echo "Platform: Linux/macOS" >> "$LOG_FILE"
echo "================================================" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

# Function to run tests for a file
run_tests_for_file() {
    local file=$1
    local description=$2
    
    echo "Testing $description..." | tee -a "$LOG_FILE"
    echo "File: $file" >> "$LOG_FILE"
    echo "Timestamp: $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
    echo "---" >> "$LOG_FILE"
    
    # Run pytest with verbose output
    if python3 -m pytest test_input.py -v --tb=short -k "$file" 2>&1 | tee -a "$LOG_FILE"; then
        echo "Result: PASSED" >> "$LOG_FILE"
        local status=0
    else
        echo "Result: FAILED" >> "$LOG_FILE"
        local status=1
    fi
    
    echo "" >> "$LOG_FILE"
    return $status
}

# Run tests for backup (original implementation)
echo "Testing original implementation (input_backup.py)..." | tee -a "$LOG_FILE"
python3 -m pytest test_input.py::test_input_backup -v --tb=short 2>&1 | tee -a "$LOG_FILE"
BACKUP_STATUS=$?
echo "" >> "$LOG_FILE"

# Run tests for refactored version
echo "Testing refactored implementation (input.py)..." | tee -a "$LOG_FILE"
python3 -m pytest test_input.py::test_input_refactored -v --tb=short 2>&1 | tee -a "$LOG_FILE"
REFACTORED_STATUS=$?
echo "" >> "$LOG_FILE"

# Determine overall status
echo "================================================" >> "$LOG_FILE"
END_TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')
echo "Test run completed at $END_TIMESTAMP" >> "$LOG_FILE"

if [ $BACKUP_STATUS -eq 0 ] && [ $REFACTORED_STATUS -eq 0 ]; then
    echo "" >> "$LOG_FILE"
    echo "MAINTENANCE PASSED" >> "$LOG_FILE"
    echo "MAINTENANCE PASSED"
    exit 0
else
    echo "" >> "$LOG_FILE"
    echo "MAINTENANCE FAILED" >> "$LOG_FILE"
    echo "MAINTENANCE FAILED"
    exit 1
fi
