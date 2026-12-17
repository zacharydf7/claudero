@echo off
rem Starts the local renewal test server. Docker Desktop must be running.
docker compose -p evermore-renewal -f "%~dp0..\tools\docker\docker-compose.yml" -f "%~dp0docker-compose.yml" up -d
if errorlevel 1 (
  echo The server did not start. Is Docker Desktop running?
  pause
  exit /b 1
)
echo.
echo The server is ready about a minute after this.
pause
