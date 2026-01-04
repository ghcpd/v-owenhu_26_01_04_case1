# Maintenance & Tests — input.py

Overview
- `input.py` — refactored, maintained version (preserves behavior for valid inputs).
- `input_backup.py` — exact backup of the original file prior to changes.
- `tests/test_input.py` — pytest suite that runs against a target file specified by
  the `TARGET_FILE` environment variable (default: `input.py`).
- `auto_test.py` — automatic test runner + logger that exercises both
  `input_backup.py` and `input.py` and writes `logs/test_run.log`.
- `run_test.sh` / `run_test.bat` — platform test runners.
- `requirements.txt`, `Dockerfile`, `setup.sh` — environment reproduction.

Quickstart (Linux/macOS)
1. python -m venv .venv
2. . .venv/bin/activate
3. pip install -r requirements.txt
4. ./run_test.sh

Windows
1. python -m venv .venv
2. .\.venv\Scripts\Activate.ps1
3. pip install -r requirements.txt
4. run_test.bat

Automatic test (cross-platform)
- `python auto_test.py` will run tests for both `input_backup.py` and `input.py`,
  write detailed logs to `logs/test_run.log`, and print a final status line
  `MAINTENANCE PASSED` or `MAINTENANCE FAILED`.

Log
- `logs/test_run.log` contains timestamped command output and final status.

Notes
- The test suite intentionally includes regressions that the original
  `input.py` exhibits (missing-field handling, non-string ids). The refactored
  `input.py` addresses those while preserving behavior for valid inputs.
