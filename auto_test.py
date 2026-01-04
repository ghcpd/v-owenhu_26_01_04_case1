"""auto_test.py

- Detects current OS and runs the appropriate test script for the primary
  evaluation environment (Linux/macOS is primary).
- Runs tests for both `input_backup.py` and `input.py` in sequence and logs
  outputs to logs/test_run.log with timestamps.
- For non-primary environments or Docker runs that cannot be executed here,
  performs a dry-run (simulation).

Exit / success criteria (implemented):
- PASS: `input.py` tests exit 0 AND `input_backup.py` tests exit non-zero (regression fixed)
- FAIL: otherwise
"""
from __future__ import annotations

import datetime
import os
import platform
import shlex
import subprocess
from typing import List

LOG_PATH = os.path.join("logs", "test_run.log")
PRIMARY_ENVS = ("Linux", "Darwin")  # primary evaluation environments

os.makedirs("logs", exist_ok=True)


def _now():
    return datetime.datetime.utcnow().isoformat() + "Z"


def _log(msg: str):
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"[{_now()}] {msg}\n")


def _run_cmd(cmd: List[str], env: dict | None = None) -> subprocess.CompletedProcess:
    _log(f"RUN: {shlex.join(cmd)}")
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, text=True)
    _log(proc.stdout)
    _log(f"EXIT CODE: {proc.returncode}")
    return proc


def run_for_target(target_file: str, executor: str) -> int:
    env = os.environ.copy()
    env["TARGET_FILE"] = target_file
    if executor == "bash":
        return _run_cmd(["bash", "run_test.sh"], env=env).returncode
    elif executor == "bat":
        return _run_cmd(["cmd", "/c", "run_test.bat"], env=env).returncode
    else:
        raise RuntimeError("unsupported executor")


def main():
    current = platform.system()
    _log(f"Auto-test started on {current}")

    # Decide which executor to actually run. Prefer primary env (bash) when
    # current platform is primary; otherwise perform a dry-run for the primary
    # environment and run the native tests in simulation.
    if current in PRIMARY_ENVS:
        real_executor = "bash"
        simulated = []
    elif current == "Windows":
        real_executor = "bat"
        simulated = ["bash"]
    else:
        real_executor = "bash"
        simulated = []

    results = {}
    for target in ["input_backup.py", "input.py"]:
        results[target] = {"simulated": False, "exit_code": None}

        # Always simulate/run the primary environment (bash) when requested.
        if "bash" in simulated:
            _log(f"DRY-RUN primary tests for {target} (simulated)")
            results[target]["primary_simulated"] = True
        else:
            results[target]["primary_simulated"] = False

        # Run native executor when available (this is authoritative for this run)
        try:
            code = run_for_target(target, real_executor)
            results[target]["exit_code"] = code
        except Exception as exc:
            _log(f"Native test execution failed for {target}: {exc}")
            results[target]["exit_code"] = 99

    # Determine pass/fail: prefer the case where backup fails and fixed passes.
    # If primary environment was simulated, fall back to native results collected above.
    backup = results.get("input_backup.py", {})
    fixed = results.get("input.py", {})

    backup_failed = backup.get("exit_code") is not None and backup.get("exit_code") != 0
    fixed_passed = fixed.get("exit_code") == 0

    final_status = "MAINTENANCE PASSED" if (backup_failed and fixed_passed) else "MAINTENANCE FAILED"
    _log(final_status)
    print(final_status)

    # exit code 0 only when maintenance passed
    raise SystemExit(0 if final_status == "MAINTENANCE PASSED" else 2)


if __name__ == "__main__":
    main()