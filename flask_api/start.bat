@echo off
echo Starting LinkedIn Scraper Flask API...
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install requirements
echo Installing requirements...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install requirements
    pause
    exit /b 1
)

REM Install Playwright browsers
echo Installing Playwright browsers...
playwright install
if errorlevel 1 (
    echo Warning: Failed to install Playwright browsers
)

REM Create necessary directories
if not exist "data" mkdir data
if not exist "logs" mkdir logs

echo.
echo Starting Flask application...
echo API will be available at: http://localhost:5000
echo Health check: http://localhost:5000/api/health
echo.

REM Start the Flask application
python run.py

pause