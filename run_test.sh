#!/usr/bin/env bash
set -euo pipefail
TARGET_FILE=${TARGET_FILE:-input.py}
export TARGET_FILE

echo "Running tests for ${TARGET_FILE}"
python -m pytest -q
