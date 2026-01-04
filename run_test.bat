@echo off
SETLOCAL
if "%TARGET_FILE%"=="" set TARGET_FILE=input.py
set TARGET_FILE=%TARGET_FILE%

echo Running tests for %TARGET_FILE%
python -m pytest -q
