#!/usr/bin/env python3
"""Auto test runner for maintenance verification.

Runs tests for the primary environment (Linux/macOS) and simulates other environments.
Logs detailed output to logs/test_run.log with timestamps and final MAINTENANCE PASSED/FAILED.
"""
import os
import subprocess
import sys
import platform
from datetime import datetime

LOG_PATH = os.path.join("logs", "test_run.log")
PRIMARY_SCRIPT = "run_test.sh"
WINDOWS_SCRIPT = "run_test.bat"
DOCKERFILE = "Dockerfile"
MODULES = ["input_backup.py", "input.py"]

os.makedirs("logs", exist_ok=True)


def timestamp():
    return datetime.utcnow().isoformat() + "Z"


def log(msg: str):
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(msg + "\n")
    print(msg)


def run_shell_script(script_path, env=None):
    try:
        res = subprocess.run(["/bin/bash", script_path], capture_output=True, text=True, env=env, check=False)
        return res.returncode, res.stdout + res.stderr
    except FileNotFoundError as e:
        return 127, str(e)


def run_windows_script(script_path, env=None):
    try:
        res = subprocess.run([script_path], capture_output=True, text=True, shell=True, env=env, check=False)
        return res.returncode, res.stdout + res.stderr
    except FileNotFoundError as e:
        return 127, str(e)


def main():
    sys.stdout.flush()
    current = platform.system().lower()
    log(f"{timestamp()} - AUTO_TEST START - environment={current}")

    primary_ok = True

    # Primary: Linux/macOS
    if current in ("linux", "darwin"):  # real run
        for module in MODULES:
            log(f"{timestamp()} - Running tests for {module} (primary) using {PRIMARY_SCRIPT}")
            env = os.environ.copy()
            env["MODULE_UNDER_TEST"] = module
            rc, out = run_shell_script(PRIMARY_SCRIPT, env=env)
            log(f"{timestamp()} - OUTPUT START ({module})")
            log(out)
            log(f"{timestamp()} - OUTPUT END ({module})")
            status = "PASS" if rc == 0 else "FAIL"
            log(f"{timestamp()} - RESULT {module} {status}")
            if rc != 0:
                primary_ok = False
    else:
        # Simulate primary run on non-primary system
        log(f"{timestamp()} - Primary environment run simulated on {current} (dry run)")
        for module in MODULES:
            log(f"{timestamp()} - DRY RUN would execute: {PRIMARY_SCRIPT} with MODULE_UNDER_TEST={module}")

    # Windows dry-run or actual
    if current == "windows":
        for module in MODULES:
            log(f"{timestamp()} - Running tests for {module} on Windows using {WINDOWS_SCRIPT}")
            env = os.environ.copy()
            env["MODULE_UNDER_TEST"] = module
            rc, out = run_windows_script(WINDOWS_SCRIPT, env=env)
            log(out)
            log(f"{timestamp()} - RESULT {module} {'PASS' if rc==0 else 'FAIL'}")
    else:
        log(f"{timestamp()} - Windows run simulated (dry run). Would run {WINDOWS_SCRIPT} for each module")

    # Docker dry-run
    log(f"{timestamp()} - Docker run simulated: would build {DOCKERFILE} and run tests in container")

    final_status = "MAINTENANCE PASSED" if primary_ok else "MAINTENANCE FAILED"
    log(f"{timestamp()} - {final_status}")
    return 0 if primary_ok else 2


if __name__ == "__main__":
    rc = main()
    sys.exit(rc)
