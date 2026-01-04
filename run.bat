@echo off
echo AI Course Scheduling System - Setup and Run
echo ========================================

echo.
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

echo Python found successfully!

echo.
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo System setup complete!
echo.
echo Choose an option:
echo 1. Run Web Interface
echo 2. Run Command Line Interface
echo 3. Run Interactive Mode
echo 4. Test System
echo 5. Exit
echo.
set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo Starting web interface...
    echo Open http://localhost:5000 in your browser
    python web_app.py
) else if "%choice%"=="2" (
    echo Running command line interface...
    python main.py
) else if "%choice%"=="3" (
    echo Running interactive mode...
    python main.py --interactive
) else if "%choice%"=="4" (
    echo Running system tests...
    python test_system.py
) else if "%choice%"=="5" (
    echo Goodbye!
) else (
    echo Invalid choice!
)

pause
