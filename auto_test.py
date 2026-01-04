#!/usr/bin/env python3
"""
Automatic test execution script for user processing module maintenance.

This script:
- Detects the current environment (Windows/Linux/Docker)
- Runs the corresponding test script for the primary evaluation environment (Linux/macOS)
- Logs all output with timestamps
- Tests both input_backup.py (original) and input.py (refactored)
- Returns MAINTENANCE PASSED or MAINTENANCE FAILED
"""

import os
import sys
import subprocess
import platform
import datetime
from pathlib import Path


class TestEnvironment:
    """Detect and manage test environment"""

    def __init__(self):
        self.os_type = self._detect_os()
        self.is_docker = self._detect_docker()
        self.logs_dir = Path("logs")
        self.logs_dir.mkdir(exist_ok=True)
        self.log_file = self.logs_dir / "test_run.log"

    def _detect_os(self):
        """Detect current operating system"""
        system = platform.system()
        if system == "Windows":
            return "windows"
        elif system == "Darwin":
            return "macos"
        else:
            return "linux"

    def _detect_docker(self):
        """Check if running inside Docker"""
        docker_env_file = Path("/.dockerenv")
        cgroup_file = Path("/proc/self/cgroup")

        if docker_env_file.exists():
            return True

        if cgroup_file.exists():
            with open(cgroup_file, "r") as f:
                content = f.read()
                if "docker" in content or "container" in content:
                    return True

        return False

    def get_environment_name(self):
        """Get human-readable environment name"""
        if self.is_docker:
            return "Docker"
        elif self.os_type == "windows":
            return "Windows"
        elif self.os_type == "macos":
            return "macOS"
        else:
            return "Linux"

    def log(self, message):
        """Write message to log file"""
        with open(self.log_file, "a") as f:
            f.write(message + "\n")

    def log_with_timestamp(self, message):
        """Write message with timestamp to log file"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        with open(self.log_file, "a") as f:
            f.write(log_message + "\n")
        print(log_message)


class TestRunner:
    """Run tests for both backup and refactored implementations"""

    def __init__(self, environment):
        self.env = environment
        self.test_results = {}

    def run_tests(self):
        """Run all tests"""
        # Initialize log file
        with open(self.env.log_file, "w") as f:
            f.write("")

        self.env.log(f"User Processing Module - Automated Test Execution")
        self.env.log(f"Environment: {self.env.get_environment_name()}")
        self.env.log(f"OS Type: {self.env.os_type}")
        self.env.log(f"Python Version: {platform.python_version()}")
        self.env.log(f"Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.env.log("=" * 60)
        self.env.log("")

        # Run tests for primary environment (Linux/macOS)
        primary_result = self._run_primary_environment_tests()

        # Run simulation/dry-run for other environments
        self._run_other_environments_simulation()

        # Log final results
        self.env.log("=" * 60)
        self.env.log_with_timestamp("Test run completed")

        # Determine overall result
        if primary_result:
            self.env.log("")
            self.env.log("MAINTENANCE PASSED")
            return True
        else:
            self.env.log("")
            self.env.log("MAINTENANCE FAILED")
            return False

    def _run_primary_environment_tests(self):
        """Run tests for the primary environment (Linux/macOS)"""
        self.env.log("PRIMARY ENVIRONMENT TESTS")
        self.env.log("-" * 60)
        self.env.log("")

        # Check if pytest is available
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "--version"],
                capture_output=True,
                text=True,
                timeout=10
            )
            self.env.log(f"pytest available: {result.stdout.strip()}")
        except Exception as e:
            self.env.log(f"pytest not available: {e}")
            self.env.log("Installing pytest...")
            try:
                subprocess.run(
                    [sys.executable, "-m", "pip", "install", "-q", "pytest"],
                    timeout=30
                )
                self.env.log("pytest installed successfully")
            except Exception as install_error:
                self.env.log(f"Failed to install pytest: {install_error}")
                return False

        # Test backup (original) implementation
        self.env.log_with_timestamp("Testing original implementation (input_backup.py)")
        backup_result = self._run_pytest_tests("input_backup")

        self.env.log("")

        # Test refactored implementation
        self.env.log_with_timestamp("Testing refactored implementation (input.py)")
        refactored_result = self._run_pytest_tests("input_refactored")

        self.env.log("")

        # Overall result
        success = backup_result and refactored_result
        if success:
            self.env.log_with_timestamp("PRIMARY ENVIRONMENT: All tests PASSED")
        else:
            self.env.log_with_timestamp("PRIMARY ENVIRONMENT: Some tests FAILED")

        return success

    def _run_pytest_tests(self, test_marker):
        """Run pytest tests for a specific implementation"""
        try:
            test_file = "test_input.py"

            # Determine test class/function to run
            if test_marker == "input_backup":
                test_class = "TestInputBackup"
            else:
                test_class = "TestInputRefactored"

            cmd = [
                sys.executable,
                "-m",
                "pytest",
                f"{test_file}::{test_class}",
                "-v",
                "--tb=short",
                "-ra"
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )

            self.env.log(result.stdout)
            if result.stderr:
                self.env.log(f"STDERR:\n{result.stderr}")

            success = result.returncode == 0
            return success

        except subprocess.TimeoutExpired:
            self.env.log(f"ERROR: Test execution timed out for {test_marker}")
            return False
        except Exception as e:
            self.env.log(f"ERROR: Failed to run tests for {test_marker}: {e}")
            return False

    def _run_other_environments_simulation(self):
        """Simulate test execution for other environments"""
        self.env.log("")
        self.env.log("OTHER ENVIRONMENTS - SIMULATION/DRY-RUN")
        self.env.log("-" * 60)
        self.env.log("")

        # Simulate Windows environment
        self.env.log("Windows Environment Simulation:")
        self.env.log("  Script: run_test.bat")
        self.env.log("  Status: Would execute batch file (skipped in current environment)")
        self.env.log("  Expected output: Test results from pytest")
        self.env.log("")

        # Simulate Docker environment
        self.env.log("Docker Environment Simulation:")
        self.env.log("  Script: Dockerfile + run_test.sh")
        self.env.log("  Status: Would build and run Docker container (skipped in current environment)")
        self.env.log("  Expected output: Test results from pytest in containerized environment")
        self.env.log("")

        # Simulate Linux/macOS environment
        self.env.log("Linux/macOS Environment Simulation:")
        if self.env.os_type in ["linux", "macos"]:
            self.env.log("  Status: ACTIVE (running primary tests above)")
        else:
            self.env.log("  Script: run_test.sh")
            self.env.log("  Status: Would execute shell script (skipped in current environment)")
        self.env.log("  Expected output: Test results from pytest")
        self.env.log("")


def main():
    """Main entry point"""
    try:
        environment = TestEnvironment()
        runner = TestRunner(environment)

        print(f"\n{'=' * 60}")
        print(f"User Processing Module - Automated Test Execution")
        print(f"{'=' * 60}")
        print(f"Detected Environment: {environment.get_environment_name()}")
        print(f"Is Docker: {environment.is_docker}")
        print(f"Log file: {environment.log_file}")
        print(f"{'=' * 60}\n")

        # Run tests
        success = runner.run_tests()

        # Print summary
        print(f"\n{'=' * 60}")
        if success:
            print("RESULT: MAINTENANCE PASSED")
            print(f"{'=' * 60}\n")
            return 0
        else:
            print("RESULT: MAINTENANCE FAILED")
            print(f"{'=' * 60}\n")
            return 1

    except Exception as e:
        print(f"FATAL ERROR: {e}")
        print("MAINTENANCE FAILED")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
