# AI-Powered SaaS Application Launcher (PowerShell)
# Enhanced version with better error handling and browser auto-launch

param(
    [switch]$SkipBrowser,
    [switch]$Verbose
)

# Set console colors for better UX
$Host.UI.RawUI.BackgroundColor = "Black"
$Host.UI.RawUI.ForegroundColor = "Green"
Clear-Host

function Write-Banner {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "   AI-POWERED PROJECT MANAGEMENT SAAS   " -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
}

function Write-Status {
    param([string]$Message, [string]$Color = "White")
    Write-Host "🚀 $Message" -ForegroundColor $Color
}

function Write-Error {
    param([string]$Message)
    Write-Host "❌ ERROR: $Message" -ForegroundColor Red
}

function Write-Success {
    param([string]$Message)
    Write-Host "✅ $Message" -ForegroundColor Green
}

function Test-Command {
    param([string]$CommandName)
    return (Get-Command $CommandName -ErrorAction SilentlyContinue) -ne $null
}

function Start-Browser {
    param([string]$Url)
    try {
        Start-Process $Url
        Write-Success "Browser launched: $Url"
    }
    catch {
        Write-Host "⚠️  Please manually open: $Url" -ForegroundColor Yellow
    }
}

# Main execution
try {
    Write-Banner
    Write-Status "Initializing AI-Powered SaaS Application..."
    
    # Change to project directory
    $ProjectPath = "E:\Jeans"
    if (-not (Test-Path $ProjectPath)) {
        Write-Error "Project directory not found: $ProjectPath"
        Read-Host "Press Enter to exit"
        exit 1
    }
    
    Set-Location $ProjectPath
    Write-Success "Changed to project directory: $ProjectPath"
    
    # Check Python installation
    if (-not (Test-Command "python")) {
        Write-Error "Python is not installed or not in PATH"
        Write-Host "Please install Python from https://python.org" -ForegroundColor Yellow
        Read-Host "Press Enter to exit"
        exit 1
    }
    Write-Success "Python detected"
    
    # Check Node.js installation
    if (-not (Test-Command "node")) {
        Write-Error "Node.js is not installed or not in PATH"
        Write-Host "Please install Node.js from https://nodejs.org" -ForegroundColor Yellow
        Read-Host "Press Enter to exit"
        exit 1
    }
    Write-Success "Node.js detected"
    
    # Create virtual environment if it doesn't exist
    if (-not (Test-Path "mas_env")) {
        Write-Status "Creating Python virtual environment..."
        python -m venv mas_env
        if ($LASTEXITCODE -ne 0) {
            Write-Error "Failed to create virtual environment"
            Read-Host "Press Enter to exit"
            exit 1
        }
        Write-Success "Virtual environment created"
    }
    
    # Activate virtual environment
    Write-Status "Activating virtual environment..."
    & ".\mas_env\Scripts\Activate.ps1"
    Write-Success "Virtual environment activated"
    
    # Install Python dependencies
    if (-not (Test-Path "mas_env\Lib\site-packages\fastapi")) {
        Write-Status "Installing Python dependencies..."
        pip install -r requirements.txt
        if ($LASTEXITCODE -ne 0) {
            Write-Error "Failed to install Python dependencies"
            Read-Host "Press Enter to exit"
            exit 1
        }
        Write-Success "Python dependencies installed"
    } else {
        Write-Success "Python dependencies already installed"
    }
    
    # Install frontend dependencies
    if (-not (Test-Path "frontend\node_modules")) {
        Write-Status "Installing frontend dependencies..."
        Set-Location "frontend"
        npm install
        if ($LASTEXITCODE -ne 0) {
            Write-Error "Failed to install frontend dependencies"
            Set-Location ".."
            Read-Host "Press Enter to exit"
            exit 1
        }
        Set-Location ".."
        Write-Success "Frontend dependencies installed"
    } else {
        Write-Success "Frontend dependencies already installed"
    }
    
    Write-Host ""
    Write-Host "=======================================" -ForegroundColor Magenta
    Write-Host "   LAUNCHING AI-POWERED SAAS...       " -ForegroundColor Yellow
    Write-Host "=======================================" -ForegroundColor Magenta
    Write-Host ""
    Write-Host "🔗 Backend API: http://localhost:8000" -ForegroundColor Cyan
    Write-Host "🌐 Frontend UI: http://localhost:3000" -ForegroundColor Cyan
    Write-Host "👤 Login: demo / demo123" -ForegroundColor Green
    Write-Host ""
    Write-Host "💡 The application will start in a few seconds..." -ForegroundColor Yellow
    Write-Host "🛑 Press Ctrl+C to stop the application" -ForegroundColor Red
    Write-Host ""
    
    # Launch browsers after a short delay
    if (-not $SkipBrowser) {
        Start-Job -ScriptBlock {
            Start-Sleep 8
            Start-Process "http://localhost:3000"
        } | Out-Null
        Write-Status "Browser will auto-launch in 8 seconds..."
    }
    
    # Start the SaaS application
    python run_saas.py
    
} catch {
    Write-Error "An unexpected error occurred: $_"
    Read-Host "Press Enter to exit"
    exit 1
} finally {
    Write-Host ""
    Write-Host "Application stopped." -ForegroundColor Yellow
    Write-Host "Thank you for using AI-Powered SaaS!" -ForegroundColor Green
    Read-Host "Press Enter to exit"
}