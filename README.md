# Maintenance audit and repair — input.py

Overview
- This change set audits and improves `input.py` while preserving its public behavior.
- Created: `input_backup.py`, `input.py` (refactored), unit tests, tooling, and a maintenance report (`report.json`).

What was added
- `input_backup.py` — original file backup
- `input.py` — refactored, validated, typed, and logged implementation
- `tests/test_input.py` — pytest suite that runs against any target module via `TARGET_MODULE` env var
- `report.json` — structured technical-debt report
- `requirements.txt`, `Dockerfile`, `setup.sh`, `run_test.sh`, `run_test.bat` — environment and test scripts
- `auto_test.py` — automatic test runner and logger
- `logs/test_run.log` — test run logs (generated when tests run)

Quick start (primary environment: Linux/macOS)

1) Create and activate a virtual environment
   - ./setup.sh
   - source .venv/bin/activate

2) Run tests (primary environment)
   - ./run_test.sh           # runs tests against ./input.py
   - ./run_test.sh ./input_backup.py  # run tests against the backup copy

3) Automatic verification (runs tests for both backup + refactored):
   - python auto_test.py
   - Check `logs/test_run.log` for timestamped output and final status line: `MAINTENANCE PASSED` or `MAINTENANCE FAILED`.

Windows
- Run tests with: `run_test.bat` or run `python auto_test.py` (auto_test simulates Windows/Docker runs).

Docker
- Build and run the container (simulated primary environment):
  - docker build -t input-maint .
  - docker run --rm input-maint

Files and purpose
- `input.py` — maintained implementation
- `input_backup.py` — original file (unchanged)
- `tests/test_input.py` — test suite (reads `TARGET_MODULE` env var)
- `report.json` — concise technical-debt report and remediation decisions
- `auto_test.py` — orchestrates tests for both files and writes `logs/test_run.log`

Logs
- Location: `logs/test_run.log`
- Each entry is timestamped. Final status lines are `MAINTENANCE PASSED` or `MAINTENANCE FAILED`.

Notes
- Changes preserve external behaviour (return values and raised exceptions) while improving validation, observability, and test coverage.
- Larger design changes (async, external retry libraries) were intentionally deferred and documented in `report.json`.
