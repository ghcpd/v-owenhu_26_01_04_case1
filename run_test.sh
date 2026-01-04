#!/usr/bin/env bash
set -euo pipefail

mkdir -p logs
pytest -q tests | tee logs/pytest_output.log
