#!/usr/bin/env bash
# Run tests for the specified module. Default: ./input.py
set -euo pipefail
TARGET=${TARGET_MODULE:-${1:-./input.py}}
echo "Running tests for ${TARGET}"
export TARGET_MODULE="${TARGET}"
python -m pytest -q
