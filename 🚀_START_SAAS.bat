@echo off
title 🚀 AI-SaaS Launcher
color 0B
mode con: cols=80 lines=30

echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                    🚀 AI-POWERED PROJECT MANAGEMENT SAAS 🚀                 ║
echo ╠══════════════════════════════════════════════════════════════════════════════╣
echo ║                                                                              ║
echo ║  🤖 Multi-Agent AI System    🎮 Gamified Experience                        ║
echo ║  🔮 Bottleneck Prediction    ⚡ Lightning Fast                             ║
echo ║  🎯 Smart Optimization       🎨 Beautiful Interface                        ║
echo ║                                                                              ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.
echo 🌟 Starting your AI-powered SaaS application...
echo.

REM Change to project directory
pushd "E:\Jeans"

REM Quick environment check
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install from https://python.org
    echo ⏸️  Press any key to exit...
    pause >nul
    exit /b 1
)

node --version >nul 2>&1  
if errorlevel 1 (
    echo ❌ Node.js not found! Please install from https://nodejs.org
    echo ⏸️  Press any key to exit...
    pause >nul
    exit /b 1
)

echo ✅ Python detected
echo ✅ Node.js detected
echo.

REM Setup virtual environment (use saas_venv for consistency)
if not exist "saas_venv" (
    echo 🔧 Creating virtual environment...
    python -m venv saas_venv
)

echo 🔌 Activating environment...
call saas_venv\Scripts\activate.bat

REM Install dependencies if needed
if not exist "saas_venv\Lib\site-packages\fastapi" (
    echo 📦 Installing Python packages...
    saas_venv\Scripts\pip.exe install -q -r requirements.txt
)

if not exist "frontend\node_modules" (
    echo 📦 Installing frontend packages...
    cd frontend && npm install --silent && cd ..
)

echo.
echo ╔══════════════════════════════════════════════════════════════════════════════╗
echo ║                            🚀 LAUNCHING APPLICATION                          ║
echo ╠══════════════════════════════════════════════════════════════════════════════╣
echo ║                                                                              ║
echo ║  🌐 Frontend: http://localhost:3000  (Opens automatically)                 ║
echo ║  🔧 Backend:  http://localhost:8000                                         ║
echo ║                                                                              ║
echo ║  👤 Login: demo / demo123                                                   ║
echo ║                                                                              ║
echo ║  💡 Browser will open automatically in a few seconds...                    ║
echo ║  🛑 Press Ctrl+C to stop the application                                   ║
echo ║                                                                              ║
echo ╚══════════════════════════════════════════════════════════════════════════════╝
echo.

REM Launch browser after delay
start /b timeout /t 10 /nobreak >nul && start http://localhost:3000

REM Start the application using virtual environment Python
saas_venv\Scripts\python.exe run_saas.py

echo.
echo 🎉 Thank you for using AI-Powered SaaS!
echo ⏸️  Press any key to exit...
pause >nul
popd