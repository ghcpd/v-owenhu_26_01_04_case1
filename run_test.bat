@echo off
REM User Processing Module - Test Execution (Windows)
REM This script runs tests for the maintained input.py

setlocal enabledelayedexpansion

echo === User Processing Module - Test Execution (Windows) ===
echo Current OS: Windows
echo.

REM Create logs directory if it doesn't exist
if not exist logs mkdir logs

REM Get current timestamp
for /f "tokens=2-4 delims=/ " %%a in ('date /t') do (set mydate=%%c-%%a-%%b)
for /f "tokens=1-2 delims=/:" %%a in ('time /t') do (set mytime=%%a:%%b)
set TIMESTAMP=%mydate% %mytime%
set LOG_FILE=logs\test_run.log

REM Initialize log file
(
    echo Starting test run at %TIMESTAMP%
    python --version
    echo Platform: Windows
    echo ================================================
    echo.
) > "%LOG_FILE%"

echo Testing original implementation (input_backup.py)... >> "%LOG_FILE%"
echo Timestamp: %TIMESTAMP% >> "%LOG_FILE%"
python -m pytest test_input.py::test_input_backup -v --tb=short >> "%LOG_FILE%" 2>&1
set BACKUP_STATUS=%ERRORLEVEL%
echo. >> "%LOG_FILE%"

echo Testing refactored implementation (input.py)... >> "%LOG_FILE%"
for /f "tokens=2-4 delims=/ " %%a in ('date /t') do (set mydate=%%c-%%a-%%b)
for /f "tokens=1-2 delims=/:" %%a in ('time /t') do (set mytime=%%a:%%b)
echo Timestamp: %mydate% %mytime% >> "%LOG_FILE%"
python -m pytest test_input.py::test_input_refactored -v --tb=short >> "%LOG_FILE%" 2>&1
set REFACTORED_STATUS=%ERRORLEVEL%
echo. >> "%LOG_FILE%"

REM Determine overall status
echo. >> "%LOG_FILE%"
echo ================================================ >> "%LOG_FILE%"
for /f "tokens=2-4 delims=/ " %%a in ('date /t') do (set mydate=%%c-%%a-%%b)
for /f "tokens=1-2 delims=/:" %%a in ('time /t') do (set mytime=%%a:%%b)
echo Test run completed at %mydate% %mytime% >> "%LOG_FILE%"

if %BACKUP_STATUS% equ 0 if %REFACTORED_STATUS% equ 0 (
    echo. >> "%LOG_FILE%"
    echo MAINTENANCE PASSED >> "%LOG_FILE%"
    echo MAINTENANCE PASSED
    exit /b 0
) else (
    echo. >> "%LOG_FILE%"
    echo MAINTENANCE FAILED >> "%LOG_FILE%"
    echo MAINTENANCE FAILED
    exit /b 1
)
