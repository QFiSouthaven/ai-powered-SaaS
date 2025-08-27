@echo off
title AI-Powered SaaS Launcher
color 0A
echo.
echo ========================================
echo   AI-POWERED PROJECT MANAGEMENT SAAS   
echo ========================================
echo.
echo Starting up your SaaS application...
echo.

REM Change to the project directory
cd /d "E:\Jeans"

REM Check if virtual environment exists
if not exist "mas_env" (
    echo Creating virtual environment...
    python -m venv mas_env
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        echo Please ensure Python is installed and available in PATH
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call mas_env\Scripts\activate.bat

REM Install dependencies if needed
if not exist "mas_env\Lib\site-packages\fastapi" (
    echo Installing Python dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Check if frontend dependencies are installed
if not exist "frontend\node_modules" (
    echo Installing frontend dependencies...
    cd frontend
    npm install
    if errorlevel 1 (
        echo ERROR: Failed to install frontend dependencies
        echo Please ensure Node.js and npm are installed
        cd ..
        pause
        exit /b 1
    )
    cd ..
)

REM Start the SaaS application
echo.
echo =======================================
echo   LAUNCHING AI-POWERED SAAS...
echo =======================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo Login: demo/demo123
echo.
echo Press Ctrl+C to stop the application
echo.

python run_saas.py

REM If we get here, the application has stopped
echo.
echo Application stopped.
pause