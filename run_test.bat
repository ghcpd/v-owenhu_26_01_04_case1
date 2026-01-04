@echo off
if not exist logs mkdir logs
pytest -q tests > logs\pytest_output.log
if %ERRORLEVEL% NEQ 0 (
  echo Tests failed & exit /b %ERRORLEVEL%
)
