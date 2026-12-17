@echo off
rem Stops the local renewal test server and keeps its characters.
docker compose -p evermore-renewal -f "%~dp0..\tools\docker\docker-compose.yml" -f "%~dp0docker-compose.yml" stop
pause
