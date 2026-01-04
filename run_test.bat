@echo off
REM Run tests for the specified module. Default: .\input.py
set TARGET=%1
if "%TARGET%"=="" set TARGET=.
set TARGET_MODULE=%TARGET%
python -m pytest -q
