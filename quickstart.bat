@echo off
echo ==================================
echo Epstein Document Analyzer
echo Quick Start Script
echo ==================================
echo.

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo X Docker is not running. Please start Docker Desktop and try again.
    pause
    exit /b 1
)

echo + Docker is running
echo.

echo What would you like to do?
echo 1^) First-time setup ^(pull models and start services^)
echo 2^) Start all services
echo 3^) Stop all services
echo 4^) View logs
echo 5^) Check status
echo 6^) Reset everything ^(WARNING: deletes all data^)
echo.
set /p choice="Enter choice [1-6]: "

if "%choice%"=="1" goto setup
if "%choice%"=="2" goto start
if "%choice%"=="3" goto stop
if "%choice%"=="4" goto logs
if "%choice%"=="5" goto status
if "%choice%"=="6" goto reset
goto invalid

:setup
echo.
echo Starting first-time setup...
echo This will take 20-60 minutes depending on your internet connection.
echo.

echo Starting Ollama...
docker-compose up -d ollama
timeout /t 10 >nul

echo Pulling LLM model (this is large, ~20GB)...
docker-compose exec ollama ollama pull qwen2.5:32b

echo Pulling embedding model...
docker-compose exec ollama ollama pull nomic-embed-text

echo Starting all services...
docker-compose up -d

echo.
echo + Setup complete!
echo.
echo Web UI: http://localhost:3000
echo API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
echo The ingestion service is now scanning your documents.
echo You can monitor progress with: docker-compose logs -f ingestion
pause
exit /b 0

:start
echo Starting all services...
docker-compose up -d
echo.
echo + Services started!
echo.
echo Web UI: http://localhost:3000
echo API: http://localhost:8000
pause
exit /b 0

:stop
echo Stopping all services...
docker-compose down
echo + Services stopped
pause
exit /b 0

:logs
echo Viewing logs (Ctrl+C to exit)...
docker-compose logs -f
exit /b 0

:status
echo Service Status:
docker-compose ps
echo.
echo Statistics:
curl -s http://localhost:8000/stats
pause
exit /b 0

:reset
set /p confirm="Are you sure you want to delete ALL data? (yes/no): "
if "%confirm%"=="yes" (
    echo Stopping and removing all services and data...
    docker-compose down -v
    echo + Everything has been reset
) else (
    echo Cancelled
)
pause
exit /b 0

:invalid
echo Invalid choice
pause
exit /b 1
