#!/bin/bash

set -e

echo "=== User Processing Module - Setup Script ==="
echo "Current OS: Linux/macOS"
echo ""

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    exit 1
fi

echo "Python version: $(python3 --version)"
echo ""

# Create logs directory
mkdir -p logs

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing dependencies from requirements.txt..."
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

echo ""
echo "=== Setup Complete ==="
echo "Virtual environment created and activated at: venv/"
echo "To activate the environment manually, run: source venv/bin/activate"
echo ""
echo "Next steps:"
echo "1. Activate environment: source venv/bin/activate"
echo "2. Run tests: ./run_test.sh"
echo "3. Or run auto_test.py: python auto_test.py"
